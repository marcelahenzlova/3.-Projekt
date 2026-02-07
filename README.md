# ELECTION SCRAPER

## Project Description

---

This project is designed to extract and process the results of the **2017 Czech parliamentary elections**.  

The official election data can be viewed at this [link](https://www.volby.cz/pls/ps2017nss/ps3?xjazyk=CZ).

## Installing Dependencies

---

All libraries required for the project are listed in the `requirements.txt` file.  
It is recommended to create a new virtual environment and install the dependencies using the following commands:

```bash
$ pip --version                     # check the version of the package manager
$ pip install -r requirements.txt   # install the required libraries
```

## Running the Script

---

The script `election-scraper.py` must be executed from the command line with two required arguments:

```bash
$ python election-scraper.py -u <district-URL> -f <output-file.csv>
```

- `-u` → URL of the election district page  
- `-f` → name of the output CSV file  

## Example Usage

---

### Extracting voting results for the Prostějov district

- **1st argument (URL):**  
  `https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103`  

- **2nd argument (output file):**  
  `vysledky_prostejov.csv`

### Run the script:

```bash
$ python election-scraper.py -u 'https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103' -f 'vysledky_prostejov.csv'
```

### Console output:

```bash
Retrieving election results for municipalities in the district 'Prostějov' from URL: 'https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103'.
Saved to file: 'vysledky_prostejov.csv'.
Program finished.
```

### Example of generated CSV file:

```csv
code,location,registered,envelopes,valid,Občanská demokratická strana,Řád národa - Vlastenecká unie,CESTA ODPOVĚDNÉ SPOLEČNOSTI,Česká str.sociálně demokrat.,Radostné Česko,STAROSTOVÉ A NEZÁVISLÍ,Komunistická str.Čech a Moravy,Strana zelených,"ROZUMNÍ-stop migraci,diktát.EU",Strana svobodných občanů,Blok proti islam.-Obran.domova,Občanská demokratická aliance,Česká pirátská strana,Referendum o Evropské unii,TOP 09,ANO 2011,Dobrá volba 2016,SPR-Republ.str.Čsl. M.Sládka,Křesť.demokr.unie-Čs.str.lid.,Česká strana národně sociální,REALISTÉ,SPORTOVCI,Dělnic.str.sociální spravedl.,Svob.a př.dem.-T.Okamura (SPD),Strana Práv Občanů
506761,Alojzov,205,145,144,29,0,0,9,0,5,17,4,1,1,0,0,18,0,5,32,0,0,6,0,0,1,1,15,0
589268,Bedihošť,834,527,524,51,0,0,28,1,13,123,2,2,14,1,0,34,0,6,140,0,0,26,0,0,0,0,82,1
589276,Bílovice-Lutotín,431,279,275,13,0,0,32,0,8,40,1,0,4,0,0,30,0,3,83,0,0,22,0,0,0,1,38,0
...
```
