import sys
import csv
import requests
import argparse
from bs4 import BeautifulSoup
from bs4.element import Tag
from typing import List, Dict, Tuple, Any, Optional, Union


parser = argparse.ArgumentParser()
parser.add_argument("-u", "--url", type=str, default="https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103", help="link to a choosen district")
parser.add_argument("-f", "--file_name", type=str, default="vysledky_prostejov.csv", help="name for csv file")


def get_csv(election_results: List[Dict[str, Any]], filename: str, is_abroad: bool) -> None:

    """
    Writes election results to a CSV file.

    Parameters:
        election_results: List of dictionaries containing election data per district.
        filename: Name of the output CSV file.
        is_abroad: Flag indicating whether the data is from abroad (True) or a Czech district (False).

    Returns:
        None
    """

    all_parties = []
    seen = set()
    id_column = "country" if is_abroad else "code"

    for entry in election_results:
        for party in entry["municipality_results"].keys():
            if party not in seen:
                seen.add(party)
                all_parties.append(party)
    
    columns = [id_column, "location"] + all_parties

    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()

        for entry in election_results:
            row = {
                id_column: entry.get("country", "") if is_abroad else entry.get("code", ""),
                "location": entry["location"]
            }

            for party in all_parties:
                row[party] = entry["municipality_results"].get(party, 0)

            writer.writerow(row)



def get_server_response(url: str) -> BeautifulSoup:

    """
    Sends a GET request to the given URL and parses the response with BeautifulSoup.

    Parameters:
        url: Target URL to fetch.

    Returns:
        BeautifulSoup object representing the HTML content of the page.
    """

    response = requests.get(url)

    if response.status_code != 200:
        sys.exit()

    return BeautifulSoup(response.text, "html.parser")



def find_relevant_tr_in_tables(soup: BeautifulSoup) -> List[Tag]:

    """
    Extracts all relevant <tr> tags from HTML tables, excluding rows with only dashes.

    Parameters:
        soup: BeautifulSoup object of the HTML page.

    Returns:
        List of relevant <tr> tags containing election data.
    """

    tr = []
    tables = soup.find_all("table")

    for table in tables:
        rows = table.select("tr:has(td)")

        for row in rows:
            tds = row.find_all("td")
     
            if all(td.get_text(strip=True) == "-" for td in tds):
                continue

            tr.append(row)

    return tr



def process_tables_for_municipality(tr: Tag) -> Dict[str, str]:

    """
    Processes a <tr> tag and extracts either general statistics or party results.

    Parameters:
        tr: A <tr> tag containing election data.

    Returns:
        Dictionary with either:
            - metadata: 'registered', 'envelopes', 'valid'
            - a party name and its vote count
    """

    tds = tr.find_all("td")

    if len(tds) != 5:
       registered = tds[-6].get_text(strip=True)  
       envelopes = tds[-3].get_text(strip=True)  
       valid = tds[-2].get_text(strip=True)  
       return {
           "registered": registered,
           "envelopes": envelopes,
           "valid": valid
       }
    
    else:
        party = tds[1].get_text(strip=True)  
        votes = tds[2].get_text(strip=True)    
        return {
            party: votes
        }



def get_municipality_results(url: str) -> Dict[str, str]:

    """
    Extracts election results for a single municipality from the given URL.

    Parameters:
        url: URL of the municipality results page.

    Returns:
        Dictionary with election results (party names and votes as strings).
    """

    soup = get_server_response(url)
    all_tr = find_relevant_tr_in_tables(soup)
    municipality_results = {}

    for tr in all_tr:
        dict = process_tables_for_municipality(tr)
        municipality_results.update(dict)

    return municipality_results



def get_precincts_list(url: str) -> List[str]:

    """
    Retrieves a list of URLs for individual precincts within a municipality.

    Parameters:
        url: URL of the municipality overview page.

    Returns:
        List of full URLs to precinct result pages.
    """

    soup = get_server_response(url)
    tags = soup.find_all("td")
    precincts_list = []

    for tag in tags:
        a_tag = tag.find("a")

        if a_tag and a_tag.has_attr("href"):
            href = a_tag["href"]
            full_url = "https://www.volby.cz/pls/ps2017nss/" + href
            precincts_list.append(full_url)

    return precincts_list



def sum_all_precincts_for_municipality(url_list: List[str]) -> Union[Dict[str, str], Dict[str, str]]:

    """
    Aggregates election results from multiple precincts into one result.

    Parameters:
        url_list: List of URLs to individual precinct result pages.

    Returns:
        Dictionary with total votes per party as integers.
    """

    result = {}

    for url in url_list:
        precinct_results = get_municipality_results(url)

        for key, value in precinct_results.items():
            cleaned_value = value.replace('\xa0', '').replace(' ', '').replace(',', '').replace('.', '')

            try:
                value_int = int(cleaned_value)
            except ValueError:
                value_int = 0

            if key in result:
                result[key] += value_int
            else:
                result[key] = value_int

    return result



def process_tables_for_abroad(tr: Tag, last_country: Optional[str]) -> Tuple[Optional[Dict[str, Union[str, Dict[str, int]]]], Optional[str]]:
    
    """
    Extracts election results from a row corresponding to voting abroad.

    Parameters:
        tr: A <tr> tag representing a location abroad.
        last_country: The last known country name, in case it's not repeated in the current row.

    Returns:
        Tuple containing:
            - A dictionary with country, location, and results
            - The updated country name
    """

    tds = tr.find_all("td")
    a_tag = tds[-1].find("a")

    href = a_tag["href"]
    url = "https://www.volby.cz/pls/ps2017nss/" + href

    if len(tds) > 2 and tds[0].has_attr("rowspan"):
        country = tds[-3].get_text(strip=True)
    elif len(tds) == 2:
        country = last_country
    else:
        return None, last_country

    location = tds[-2].get_text(strip=True)
    municipality_results = get_municipality_results(url)

    return {
        "country": country,
        "location": location,
        "municipality_results": municipality_results
    }, country



def process_tables_for_districts(tr: Tag) -> Optional[Dict[str, Union[str, Dict[str, int]]]]:

    """
    Extracts election results from a district row.

    Parameters:
        tr: A <tr> tag representing a district.

    Returns:
        Dictionary with district code, location name, and aggregated election results.
    """

    tds = tr.find_all("td")
    a_tag = tds[-1].find("a")

    href = a_tag["href"]
    url = "https://www.volby.cz/pls/ps2017nss/" + href

    code = tds[-3].get_text(strip=True)
    location = tds[-2].get_text(strip=True)

    if "vyber" in href:
        municipality_results = get_municipality_results(url)
    else:
        url_list = get_precincts_list(url)
        municipality_results = sum_all_precincts_for_municipality(url_list)
   
    return {
        "code": code,
        "location": location,
        "municipality_results": municipality_results
    }



def get_election_results(url: str) -> List[Dict[str, Union[str, Dict[str, int]]]]:

    """
    Retrieves and processes all election results from a given district or abroad URL.

    Parameters:
        url: The URL to the district or abroad results page.

    Returns:
        List of dictionaries containing election data per location.
    """

    soup = get_server_response(url)
    all_tr = find_relevant_tr_in_tables(soup)
    election_results = []
    last_country = None

    for tr in all_tr:
        if url == "https://www.volby.cz/pls/ps2017nss/ps36?xjazyk=CZ":
            dict, last_country = process_tables_for_abroad(tr, last_country)
        else:
            dict = process_tables_for_districts(tr)
      
        election_results.append(dict)
    
    return election_results



def get_districts_list(url: str) -> List[Dict[str, str]]:

    """
    Retrieves a list of all districts and their associated URLs.

    Parameters:
        url: URL of the main election page listing all districts.

    Returns:
        List of dictionaries with 'url' and 'name' keys for each district.
    """

    soup = get_server_response(url)
    districts_list = []
    tables = soup.find_all("table")

    for table in tables:
        rows = table.find_all("tr")

        for row in rows:
            columns = row.find_all("td")

            if len(columns) >= 4:
                name_td = columns[1]
                link_td = columns[3]
                a_tag = link_td.find("a")

                if a_tag and a_tag.has_attr("href"):
                    href = a_tag["href"]
                    url = "https://www.volby.cz/pls/ps2017nss/" + href
                    name = name_td.get_text(strip=True)
                    districts_list.append({
                        "url": url,
                        "name": name
                    })

    return districts_list



def main():

    """
    Main function that handles Command-Line Interface arguments and coordinates the extraction,
    processing, and writing of election results into a CSV file.
    """

    args = parser.parse_args()
    url = args.url
    filename = args.file_name
    is_abroad = "ps36" in url

    if not filename.endswith(".csv"):
        print("❌ Missing '.csv' file extension in the filename. Exiting program.")
        sys.exit()

    districts_list = get_districts_list("https://www.volby.cz/pls/ps2017nss/ps3?xjazyk=CZ")

    if not any(d['url'] == url for d in districts_list):
        print("❌ Invalid URL provided. Exiting program.")
        sys.exit()

    else:
        for district in districts_list:
            if url == district['url']:
                print(f"Retrieving election results for municipalities in the region '{district['name']}' from url: '{url}'.")
                election_results = get_election_results(url)
                if election_results:
                    get_csv(election_results, filename, is_abroad)
                    print(f"Saved to the file '{filename}'.")
                else:
                    print("❌ Error: Election results are empty.")

    print(f"Program finished.")

if __name__ == "__main__":
    main()