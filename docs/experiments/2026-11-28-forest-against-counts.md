# The published traffic forest against our own counts

- Date: 28 Nov 2026, afternoon. Run by an AI assistant at Ivan's request ("verify the data").
- Question (Q16 of `docs/SPEC.md`): can the published random forest give the traffic of a road that has no
  count, well enough to price its detour?
- **Answer: no.** It holds our roads and its licence is open, but for a single road its range is too wide and
  its middle value is often several times off. It is not used for euros (requirement D9).

## 1. The data

| | |
|---|---|
| Data set | "Data of: a global time series of traffic volumes on extra-urban roads", van Strien and Grêt-Regamey, ETH Zürich. DOI `10.3929/ethz-b-000666313` |
| Method | Quantile regression forest; per road section the median daily traffic and the 5 % and 95 % bounds |
| Licence | Creative Commons Attribution 4.0 International (read from the repository record) |
| Version | Archive of 19 Jan 2026, 3,293,897,250 bytes. Its README says the 2015 files are unchanged from 2024 |
| File read | `2015/GRIP4_ExSet_2015_AADTpred_20240312` (.shp and .dbf), 3,300,765 road sections, World Mollweide |
| What was kept | The 1,035 sections inside three boxes: Evros (26.15-26.70 E, 41.05-41.75 N), Gabrovo (25.15-25.50 E, 42.70-43.05 N), Tsarevo (27.55-27.95 E, 42.05-42.55 N) |

The archive was read in parts over the network and was not stored; the server limits the request rate.

## 2. The comparison

Sections of at least 1.5 km within 3 km of the named place. Road type: 1 highway, 2 primary, 3 secondary.

| Road and place | Our figure, vehicles a day | Forest: median (5 %-95 %) | Our figure inside the range? | Median against ours |
|---|---|---|---|---|
| Road 51, Soufli bypass | 2,009 to 3,591 (counts, Jan-Aug 2016; 2,137 in Feb) | 14,439 (4,074-43,274) | **No: below the lower bound** | 4 to 7 times too high |
| Road 51, Didymoteicho - Thourio | 4,954 to 5,889 (counts, 2015-16) | 15,623 (1,782-40,136) | Yes | About 3 times too high |
| Road 52, Kastanies - Krios | 1,772 to 2,748 (counts, 2015-16) | 3,308 (610-20,828) | Yes | 1.2 to 1.9 times too high |
| Road I-5, Gabrovo centre (corrected 28 Nov, decision 032: the note first called it "north of Gabrovo") | 4,631 (study, 2008); 5,071 (its forecast for 2020) | 4,202 (2,808-6,651) | Yes | Within 20 % |
| Road I-5, Gabrovo - Shipka, the pass (corrected 28 Nov, decision 032: 1,788 and 2,215 are the approach to Gabrovo from the north) | 4,379 (study, 2008); 4,723 (forecast 2020) | 5,400 (1,743-14,445) | Yes | About 1.2 times too high |
| Road II-99, Chernomorets - Primorsko | 10,000 to 15,000 (test counts, 2014) | 3,000 (676-17,987) | Yes | 3 to 5 times too low |

Width of the forest's range (95 % bound divided by 5 % bound) over the 160 longer sections of the three
boxes: median 22; from 10 to 50 for most.

## 3. What it shows

- Our figure lies inside the forest's range in five of six cases, but the range is so wide that this says
  little: a cost computed from it would span a factor of about 20.
- The middle value is right for one road (I-5 north of Gabrovo; Bulgarian E-road counts were in the forest's
  training data) and 2 to 7 times off for the other five, in both directions.
- Greece was not in the training data. Both sections of road 51 come out far too high.
- For the Tsarevo cut (Primorsko - Tsarevo) the forest gives about 2,300 to 3,000 (450-15,750). No count
  exists there to compare with.

## 4. Limits of this check

- Place coordinates were typed from memory and are good to a kilometre or two; the counting stations' exact
  positions are not published in the files we have, so each row matches a section near the named place.
- The counts are from 2014-2016, the Gabrovo figures from a traffic study of 2008, the forest from 2015.
- Six comparisons are few. They are all we have.
- The check can be repeated. The 1,035 sections are saved in `docs/experiments/data/forest-sections-2015.json`
  (752 KB, with its checksum and origin in `docs/experiments/data/sources.json`); the table of section 2 is
  rebuilt from it by `python3 docs/experiments/code/compare_forest_with_counts.py`. The two scripts that read the
  archive over the network are next to it. The archive itself (3.3 GB) is not in the repository.
