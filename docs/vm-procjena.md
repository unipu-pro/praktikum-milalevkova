# Procjena troškova virtualnog poslužitelja

## 1. Zahtjevi sustava

| Zahtjev               | Vrijednost                                         |
| --------------------- | -------------------------------------------------- |
| Aplikacija            | Next.js, statički export                           |
| Broj stranica         | Najviše 20                                         |
| Videi                 | 1,4 GB, 1080p, 5 Mbit/s po gledatelju              |
| Slike                 | 600 MB                                             |
| Broj korisnika        | Najviše 100 dnevno                                 |
| Lokacija korisnika    | New York                                           |
| Istovremeni korisnici | Najviše 20                                         |
| Arhitektura           | Jedan VM, bez CDN-a, redundancije i load balancera |
| Rast sadržaja         | Nema                                               |
| Model plaćanja        | On-demand                                          |
| Regija                | Najbliža Zagrebu – Milano                          |
| Web poslužitelj       | nginx                                              |
| Alternativa           | YouTube embed                                      |

## 2. Procjena resursa

| Resurs                                  | Izračun                                      | Procjena               |
| --------------------------------------- | -------------------------------------------- | ---------------------- |
| Disk (streaming)                        | 3 GB OS + 1,4 GB videa + 0,6 GB slika = 5 GB | 20 GB                  |
| Disk (YouTube embed)                    | 3 GB OS + 0,6 GB slika = 3,6 GB              | 20 GB                  |
| Vršna propusnost (streaming)            | 20 × 5 Mbit/s                                | 100 Mbit/s             |
| Procijenjena propusnost (YouTube embed) | 20 × (600 MB / 20) × 8 / 60 s                | 80 Mbit/s              |
| Mjesečni odlazni promet (streaming)     | 100 × 2 GB × 30                              | 6000 GB (~5590 GiB)    |
| Mjesečni odlazni promet (YouTube embed) | 100 × 0,6 GB × 30                            | 1800 GB (~1680 GiB)    |
| vCPU                                    | Posluživanje statičnih datoteka              | 1 vCPU ili shared-core |
| RAM                                     | OS + nginx                                   | 1–2 GB                 |

### Obrazloženje

- Odabran je disk od 20 GB kako bi ostalo dovoljno prostora za build, logove i nadogradnje.
- Pretpostavlja se da svaki korisnik jednom dnevno pregleda sav sadržaj.
- Kod YouTube embeda pretpostavlja se da su slike ravnomjerno raspoređene na 20 stranica i da 20 korisnika istovremeno učitava po jednu stranicu unutar 60 sekundi. Stvarna vršna propusnost može biti drugačija.
- nginx poslužuje statične datoteke pa nema potrebe za velikim brojem vCPU-a.
- Odabirom 2 GB RAM-a ostaje više prostora za page cache.

### Trajanje videa

1,4 × 8000 = 11200 Mbit

11200 / 5 = 2240 sekundi

2240 / 60 ≈ 37 minuta

## 3. GCP – odabir VM-a

- Regija: Milan (europe-west8)
- Operacijski sustav: Debian
- Model plaćanja: On-demand
- Vrijeme korištenja: 730 sati mjesečno
- Disk: Balanced persistent disk, 20 GiB
- Datum procjene: 1.12.2026.

| Tip VM-a  | vCPU (shared-core) | Trajni kapacitet vCPU | RAM   | Mjesečna cijena s diskom |
| --------- | ------------------ | --------------------- | ----- | ------------------------ |
| e2-micro  | 2                  | 0,25                  | 1 GiB | $9.41                    |
| e2-small  | 2                  | 0,5                   | 2 GiB | $16.51                   |
| e2-medium | 2                  | 1                     | 4 GiB | $30.69                   |

### Obrazloženje odabira VM-a

Odabrala sam e2-small jer ima 2 GiB RAM-a i odgovara rangu AWS instance. e2-micro ima samo 1 GiB RAM-a, dok e2-small ostavlja više prostora za page cache.

e2-medium nije potreban jer se radi o statičnoj web-aplikaciji koja ne zahtijeva puno procesorskih resursa ni RAM-a.

Shared-core instance imaju dva vCPU-a, ali trajno mogu koristiti samo dio njihovog kapaciteta. Po potrebi mogu kratkotrajno koristiti puni kapacitet oba vCPU-a.

### Usporedba odlaznog prometa

- Mjesečni odlazni promet: 5590 GiB
- Izvor: Milan (europe-west8)
- Lokacija korisnika: North America

| Network service tier | Odlazni promet mjesečno | Ukupno s VM-om i diskom |
| -------------------- | ----------------------- | ----------------------- |
| Standard tier        | $458.15                 | $474.66                 |
| Premium tier         | $625.14                 | $641.65                 |

Odabrala sam Standard tier jer je za $166.99 mjesečno jeftiniji od Premium tiera.

### YouTube embed

- Mjesečni odlazni promet: 1680 GiB
- Network service tier: Standard tier

| Stavka          | Mjesečna cijena |
| --------------- | --------------- |
| e2-small + disk | $16.51          |
| Odlazni promet  | $125.80         |
| **Ukupno**      | **$142.31**     |

### Spremljeni GCP izračun

[GCP Pricing Calculator](https://cloud.google.com/products/calculator?dl=CjhDaVE0WVRRNE1UY3dPUzAyWVRWbUxUUmpOV0l0WWpRME1pMW1PV016WmpCaVlXRmxPVFlRQVE9PRAIGiREMDY1NDBBRS1GNjNELTQ0QTUtQTNEMy00QTI3MzQ2RThGMjM)

## 4. AWS – isti rang VM-a

- Regija: Europe (Milan), eu-south-1
- Operacijski sustav: Linux
- Model plaćanja: On-demand
- Vrijeme korištenja: 730 sati mjesečno
- Datum procjene: 1.12.2026.

| Tip VM-a  | vCPU | RAM   | Cijena po satu | Mjesečna cijena |
| --------- | ---- | ----- | -------------- | --------------- |
| t4g.small | 2    | 2 GiB | $0.0192        | $14.02          |
| t3.small  | 2    | 2 GiB | $0.0240        | $17.52          |

Odabrala sam t4g.small jer je dostupan u Milanu i jeftiniji je od t3.small, a ima isti broj vCPU-a i istu količinu RAM-a.

Izračun mjesečne cijene VM-a:

0.0192 × 730 = $14.016 ≈ $14.02

### Mrežna propusnost

| Tip VM-a   | Bazna propusnost | Vršna propusnost |
| ---------- | ---------------- | ---------------- |
| t4g.micro  | 64 Mbit/s        | 5 Gbit/s         |
| t4g.small  | 128 Mbit/s       | 5 Gbit/s         |
| t4g.medium | 256 Mbit/s       | 5 Gbit/s         |

Za streaming je potrebna propusnost od 100 Mbit/s. t4g.micro ima baznu propusnost od 64 Mbit/s pa ne zadovoljava taj zahtjev.

t4g.small ima baznu propusnost od 128 Mbit/s, što je dovoljno za procijenjeno opterećenje. Zbog toga nema potrebe za odabirom veće instance.

Izvor: [AWS EC2 – Network specifications](https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html#gp_network)

### Disk – EBS

- Tip diska: General Purpose SSD (gp3)
- Veličina: 20 GB
- IOPS: 3000
- Throughput: 125 MB/s
- Mjesečna cijena diska: $1.85

### Odlazni promet – streaming

- Outbound Data Transfer: Internet
- Mjesečni odlazni promet: 6000 GB

| Stavka         | Mjesečna cijena |
| -------------- | --------------- |
| t4g.small      | $14.02          |
| EBS gp3        | $1.85           |
| Odlazni promet | $540.00         |
| **Ukupno**     | **$555.87**     |

### Odlazni promet – YouTube embed

- Outbound Data Transfer: Internet
- Mjesečni odlazni promet: 1800 GB

| Stavka         | Mjesečna cijena |
| -------------- | --------------- |
| t4g.small      | $14.02          |
| EBS gp3        | $1.85           |
| Odlazni promet | $162.00         |
| **Ukupno**     | **$177.87**     |

### Spremljeni AWS izračun

[AWS Pricing Calculator](https://calculator.aws/#/estimate?id=3004d15e1754e2d24b1118319f354722e53f34e8)

## 5. Usporedba i pitanja

### Usporedba mjesečnih troškova

| Stavka                         | GCP (Milan)     | AWS (Milan) |
| ------------------------------ | --------------- | ----------- |
| Tip VM-a                       | e2-small        | t4g.small   |
| vCPU                           | 2 (shared-core) | 2           |
| RAM                            | 2 GiB           | 2 GiB       |
| VM mjesečno                    | $14.19          | $14.02      |
| Disk mjesečno                  | $2.32           | $1.85       |
| Odlazni promet (streaming)     | $458.15         | $540.00     |
| Odlazni promet (YouTube embed) | $125.80         | $162.00     |
| Ukupno (streaming)             | $474.66         | $555.87     |
| Ukupno (YouTube embed)         | $142.31         | $177.87     |

GCP je povoljniji u oba slučaja. Kod streaminga je
jeftiniji za $81.21 mjesečno, a kod YouTube embeda
za $35.56 mjesečno.

### Pitanja

#### 1. Koja je stavka najskuplja i koliko puta je skuplja od VM-a? Što bi se dogodilo s računom da stranica postane popularna (1000 korisnika dnevno)?

Najskuplja stavka je odlazni promet.

- GCP: 458.15 / 14.19 ≈ 32 puta
- AWS: 540.00 / 14.02 ≈ 39 puta

Ako bi stranica imala 1000 korisnika dnevno, mjesečni odlazni promet povećao bi se na:

1000 × 2 GB × 30 = 60 000 GB (60 TB)

Ako se broj istovremenih korisnika poveća na 200, potrebna propusnost iznosila bi:

200 × 5 Mbit/s = 1000 Mbit/s = 1 Gbit/s

Mjesečni troškovi narasli bi na nekoliko tisuća dolara.
U tom slučaju preporučila bih korištenje CDN-a ili
video platforme umjesto odabira većeg VM-a.

#### 2. Svi korisnici su u New Yorku, a VM je u Milanu. Koliko otprilike iznosi latencija? Smeta li to gledanju videa koji se bufferira? Smeta li učitavanju stranice? Što biste preporučili klijentu i koji razlog bi mogao opravdati regiju u Europi?

Procijenjena latencija između New Yorka i Milana iznosi
oko 90–110 ms RTT.

Kod gledanja videa koji se bufferira latencija uglavnom
utječe na početak reprodukcije i premotavanje videa.

Kod učitavanja web-stranice latencija je primjetnija
jer se stranica može učitavati oko 0,3–0,5 sekundi dulje.

Klijentu bih preporučila regiju bližu korisnicima,
primjerice us-east4 (Sjeverna Virginija).

Odabir europske regije mogao bi se opravdati zahtjevom
da podaci ostanu unutar EU-a ili ako se ostatak
infrastrukture nalazi u Europi.

Latenciju nisam mogla izmjeriti jer stranica gcping.com
nije dostupna. Procjena latencije od 90–110 ms RTT
preuzeta je iz skripte.

#### 3. Što se mijenja s YouTube embedom? Koliko se smanjuje račun, mijenja li se tip VM-a i disk, i što klijent gubi tom odlukom?

Korištenjem YouTube embeda videi se više ne poslužuju
s vlastitog VM-a. Mjesečni odlazni promet smanjuje se
sa 6000 GB na 1800 GB, odnosno za 70 %.

GCP:

- Streaming: $474.66
- YouTube embed: $142.31
- Ušteda: $332.35 (oko 70 %)

AWS:

- Streaming: $555.87
- YouTube embed: $177.87
- Ušteda: $378.00 (oko 68 %)

Moguće je koristiti manji disk jer više nije potrebno
pohranjivati videe. Mogao bi se koristiti i manji VM
ako njegova mrežna propusnost zadovoljava potrebe
učitavanja slika i ostalog sadržaja.

Nedostatak YouTube embeda je manja kontrola nad
prikazom videa, reklamama, preporukama, kolačićima
i analitikom gledanja. Klijent također postaje ovisan
o YouTube platformi i njezinim uvjetima korištenja.
