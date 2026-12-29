# ax-testdb: overlevering fra "IT"

En lokal SQL Server med en fiktiv, AX-lignende database. Du bygger selv MCP-serveren, der forbinder til den.

Alle kunder, leverandører, varer, priser og tal er opdigtede. Kun de fem brandnavne er Millarcos. Skemaet er et forenklet udsnit i stil med AX 2012. Hvilken version Millarco kører, og hvordan deres tabeller er tilpasset, skal du spørge om.

## Start

Kræver Docker Desktop. I PowerShell, i denne mappe:

```powershell
Copy-Item .env.example .env
docker compose up -d
docker compose logs -f ax-init
```

Vent på `FAERDIG: MicrosoftDynamicsAX er klar`, og tryk Ctrl+C. Første gang hentes et stort image, så det tager lidt tid.

| Opgave | Kommando |
|---|---|
| Stop (data bevares) | `docker compose down` |
| Slet alt og start forfra | `docker compose down -v` og derefter `docker compose up -d` |
| Fejl ved opstart | `docker compose logs ax-sql ax-init` |

Er port 1433 optaget, så ret `AX_PORT` i `.env`.

## Forbindelse

| | |
|---|---|
| Server | `localhost`, port `1433` |
| Database | `MicrosoftDynamicsAX` |
| Login | `mcp_reader` |
| Kodeord | `MCP_READER_PASSWORD` i `.env` |
| Certifikat | Selvsigneret, så klienten skal have "trust server certificate" slået til. Kun acceptabelt lokalt. |

Kører din MCP-server selv i Docker, så sæt den på netværket `ax-net` og brug værtsnavnet `ax-sql`.

`sa` er IT's konto. Brug den kun til at kigge i databasen, aldrig fra MCP-serveren.

## Adgang for mcp_reader

Kun `SELECT`. Kolonnerne herunder er spærret, så `SELECT *` fejler på de fire tabeller.

| Objekt | Adgang |
|---|---|
| `INVENTTABLE`, `ECORESPRODUCT`, `ECORESPRODUCTTRANSLATION` | Alt |
| `INVENTSUM`, `INVENTDIM`, `INVENTLOCATION` | Alt |
| `SALESTABLE`, `CUSTINVOICEJOUR`, `CUSTINVOICETRANS`, `PURCHTABLE` | Alt |
| `DIRPARTYTABLE` | Alt |
| `MILSALESPRICEVIEW` | Alt (salgspriser i DKK) |
| `CUSTTABLE` | Ikke `CREDITMAX`, `VATNUM`, `EMAIL` |
| `VENDTABLE` | Ikke `BANKACCOUNT` |
| `SALESLINE` | Ikke `COSTPRICE` |
| `PURCHLINE` | Ikke `PURCHPRICE`, `LINEAMOUNT`, `CURRENCYCODE` |
| `INVENTTABLEMODULE` (kostpriser), `HCMWORKER` (løn) | Ingen |

## Tabellerne

| Tabel | Indhold | Kobles via |
|---|---|---|
| `INVENTTABLE` | Varer, brand i `MILBRANDID` | `PRODUCT` = `ECORESPRODUCT.RECID` |
| `ECORESPRODUCTTRANSLATION` | Varenavne pr. sprog (`da`, `en-us`) | `PRODUCT` = `ECORESPRODUCT.RECID` |
| `INVENTSUM` | Lagerbeholdning pr. vare og dimension | `ITEMID`, `INVENTDIMID` |
| `INVENTDIM` | Oversætter `INVENTDIMID` til en lokation | `INVENTLOCATIONID` |
| `CUSTTABLE`, `VENDTABLE` | Kunder og leverandører. Navnet ligger i `DIRPARTYTABLE` | `PARTY` = `DIRPARTYTABLE.RECID` |
| `SALESTABLE`, `SALESLINE` | Salgsordrer, hoved og linjer | `SALESID`, `CUSTACCOUNT` |
| `CUSTINVOICEJOUR`, `CUSTINVOICETRANS` | Fakturaer, hoved og linjer. Omsætning hentes her | `INVOICEID`, `INVOICEACCOUNT` |
| `PURCHTABLE`, `PURCHLINE` | Indkøbsordrer | `PURCHID`, `ORDERACCOUNT` |

I `INVENTSUM`: `PHYSICALINVENT` er på lager, `RESERVPHYSICAL` er reserveret, `AVAILPHYSICAL` er til rådighed, `ONORDER` er i åbne salgsordrer, og `ORDERED` er på vej fra leverandør.

### Talkoder

| Felt | Værdier |
|---|---|
| `SALESSTATUS` | 1 åben, 2 leveret, 3 faktureret, 4 annulleret |
| `SALESTYPE` | 3 salgsordre |
| `PURCHSTATUS` | 1 åben, 2 modtaget, 3 faktureret, 4 annulleret |
| `CUSTTABLE.BLOCKED` | 0 nej, 1 fakturering, 2 alt |
| `PARTYTYPE` | 1 person, 2 organisation |

### Faldgruber

- **`DATAAREAID` er firmaet.** `mil` er det rigtige, `tst` er et testfirma med vilde tal. Filtrér og join altid på den, hvor kolonnen findes.
- **`1900-01-01` betyder "ingen dato"**, fx i `CONFIRMEDDLV`.
- **Beløb** i `LINEAMOUNT` og `INVOICEAMOUNT` er i ordrens valuta. Felter, der ender på `MST`, er i DKK.
- **Tal** er `numeric(32,16)`, og de bliver til `Decimal` i Python.
- **Oversættelser** kan mangle på engelsk.
- **Data slutter 29-12-2026.** Spørg derfor med faste datoer, ikke `GETDATE()`.

## Kontroltal

Brug dem til at tjekke, at dine tools svarer rigtigt. Alle er for `mil`.

| Spørgsmål | Svar |
|---|---|
| Hvor mange 100103 er til rådighed på lokation HL? | 84 (96 på lager) |
| Hvad var den fakturerede omsætning i 2026 i DKK? | 18.292.566,89 |
| Hvilket brand solgte for mest i 2026? | Tyzon, 6.306.655,36 DKK |
| Hvem var største kunde i 2026? | Birkelse Varehus A/S, 1.338.181,26 DKK |
| Hvor mange ordrer har åbne linjer med ønsket afsendelse før 29-12-2026? | 33 ordrer, 38 linjer |
| Hvor mange varer på HL har flere i ordre end på lager? | 8 |

## Overvej selv

1. IT gav dig adgang til hele `DIRPARTYTABLE`. Hvad ligger der ud over kunder og leverandører, og er det i orden, at AI'en ser det?
2. Hvad gør din server, hvis et spørgsmål rammer 6.000 rækker?
3. Hvad får brugeren at vide, når databasen er nede eller afviser adgang?
