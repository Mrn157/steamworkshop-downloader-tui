import json
import urllib.request
import urllib.parse

api_url = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"

def get_app_id(workshopID): # workshopID is a placeholder variable which then get moved o/n data =
     # API STUFF
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    # print(raw_text)

    parsed = json.loads(raw_text) # Like urlencode, converts raw_text, in this case,  into a python dictionary
    # remember goto response goto publishedfile details .....  grab the first item in publishedfiledetails which is the first and only mod,  and assign it to "consumer_app_id":108600-,
    app_id = parsed["response"]["publishedfiledetails"][0]["consumer_app_id"]
    return app_id # remeber that this hands the app_id back to whoever called this function

def get_name_of_mod(workshopID): # workshopID is a placeholder variable which then get moved o/n data =
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    parsed = json.loads(raw_text) # Like urlencode, converts raw_text, in this case,  into a python dictionary
    # remember goto response goto publishedfile details .....  grab the first item in publishedfiledetails which is the first and only mod,  and assign it to "consumer_app_id":108600-,
    name_of_mod = parsed["response"]["publishedfiledetails"][0]["title"]
    return name_of_mod

def get_time_of_mod(workshopID): # workshopID is a placeholder variable which then get moved o/n data =
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    parsed = json.loads(raw_text) # Like urlencode, converts raw_text, in this case,  into a python dictionary
    # remember goto response goto publishedfile details .....  grab the first item in publishedfiledetails which is the first and only mod,  and assign it to "consumer_app_id":108600-,
    name_of_mod = parsed["response"]["publishedfiledetails"][0]["time_updated"]
    return name_of_mod

def get_size_of_mod(workshopID):
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    parsed = json.loads(raw_text)
    size_of_mod = int(parsed["response"]["publishedfiledetails"][0]["file_size"])
    return size_of_mod

def get_mod_information(workshopID):
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    parsed = json.loads(raw_text)

    name_of_mod = parsed["response"]["publishedfiledetails"][0]["title"]
    description = parsed["response"]["publishedfiledetails"][0]["description"])
    tags = parsed["response"]["publishedfiledetails"][0]["tags"])
    size_of_mod = int(parsed["response"]["publishedfiledetails"][0]["file_size"])
    subscriptions = parsed["response"]["publishedfiledetails"][0]["subscriptions"])
    favorited = parsed["response"]["publishedfiledetails"][0]["favorited"])

    return name_of_mod, description, tags, size_of_mod, subscriptions, favorited
