from django.shortcuts import render

# Create your views here.

import os
import random
from datetime import datetime

import requests
from dotenv import load_dotenv
from pymongo import MongoClient

from django.shortcuts import render, redirect

from .forms import ContinentForm

# Load .env
load_dotenv()
OWM_API_KEY = os.getenv("OWM_API_KEY")

MONGO_URI = "mongodb://172.31.76.215:27017/"
client = MongoClient(MONGO_URI)
db = client["geo_weather"]
collection = db["searches"]


def continent_form_view(request):
    form = ContinentForm()
    return render(request, "continent_form.html", {
        "form": form,
        "has_api_key": bool(OWM_API_KEY),
    })


def search_countries(request):
    if request.method != "POST":
        return redirect("continent_form")

    form = ContinentForm(request.POST)
    if not form.is_valid():
        return render(request, "continent_form.html", {
            "form": form,
            "has_api_key": bool(OWM_API_KEY),
        })

    continent = form.cleaned_data["continent"]

    countries_url = f"https://restcountries.com/v3.1/region/{continent}"
    resp = requests.get(countries_url, timeout=10)
    if resp.status_code != 200:
        return render(request, "search_results.html", {
            "continent": continent.title(),
            "results": [],
            "error": f"REST Countries API error: {resp.status_code}",
        })

    data = resp.json()

    countries_with_capital = [c for c in data if c.get("capital")]
    if not countries_with_capital:
        return render(request, "search_results.html", {
            "continent": continent.title(),
            "results": [],
            "error": "No countries with capitals found.",
        })

    # Pick up to 5 random countries
    selected = random.sample(
        countries_with_capital,
        k=min(5, len(countries_with_capital))
    )

    results = []

    for country in selected:
        name = country["name"]["common"]
        capital = country["capital"][0]
        country_code = country.get("cca2", "")

        query_city = f"{capital},{country_code}" if country_code else capital
        weather_url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": query_city,
            "appid": OWM_API_KEY,
            "units": "metric",
        }
        w_resp = requests.get(weather_url, params=params, timeout=10)
        w_data = w_resp.json()

        if w_resp.status_code == 200 and "main" in w_data:
            temp = w_data["main"]["temp"]
            desc = w_data["weather"][0]["description"]
        else:
            temp = None
            desc = w_data.get("message", "No weather data")

        results.append({
            "country": name,
            "capital": capital,
            "temperature": temp,
            "description": desc,
        })

    doc = {
        "continent": continent,
        "created_at": datetime.utcnow(),
        "results": results,
    }
    collection.insert_one(doc)

    return render(request, "search_results.html", {
        "continent": continent.title(),
        "results": results,
        "error": None,
    })


def history_view(request):
    docs = collection.find().sort("created_at", -1).limit(10)
    history = list(docs)

    return render(request, "history.html", {
        "history": history,
    })

