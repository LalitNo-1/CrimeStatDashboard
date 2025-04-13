from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
import os
from django.conf import settings
from django.http import HttpResponse
from django.contrib.auth import logout
from django.db.models import Sum, Count
from .models import CrimeAgainstWomen
import json # Import json


@login_required
def home(request):
    # Get the district with the highest total crime count
    # Group by district and state_ut, sum total crimes, and order by total crimes descending
    dangerous_district_data = CrimeAgainstWomen.objects.values('district', 'state_ut') \
        .annotate(total_crimes=Sum('total_crime')) \
        .order_by('-total_crimes') \
        .first()
    
    # If we found data, format the total crimes
    if dangerous_district_data:
        dangerous_district = {
            'name': dangerous_district_data['district'],
            'state': dangerous_district_data['state_ut'],
            'total_crimes': "{:,}".format(dangerous_district_data['total_crimes'])
        }
    else:
        dangerous_district = {
            'name': 'Data unavailable',
            'state': '',
            'total_crimes': '0'
        }
    
    # Get top 3 states with most crimes
    top_states_data = CrimeAgainstWomen.objects.values('state_ut') \
        .annotate(total_crimes=Sum('total_crime')) \
        .order_by('-total_crimes')[:3]
    
    top_states = []
    for state in top_states_data:
        top_states.append({
            'name': state['state_ut'],
            'total_crimes': "{:,}".format(state['total_crimes'])
        })
    
    # Calculate national crime breakdown for graphs
    national_totals = CrimeAgainstWomen.objects.aggregate(
        total_rape=Sum('rape'),
        total_kidnapping=Sum('kidnapping_abduction'),
        total_dowry=Sum('dowry_deaths'),
        total_assault=Sum('assault_on_women'),
        total_cruelty=Sum('cruelty_by_husband'),
        total_importation=Sum('importation_of_girls'),
        total_insult=Sum('insult_to_modesty'),
        grand_total=Sum('total_crime')
    )

    # Prepare data for Chart.js (ensure values are not None)
    crime_labels = ['Rape', 'Kidnapping', 'Dowry Deaths', 'Assault', 'Cruelty', 'Insult', 'Importation']
    crime_data = [
        national_totals.get('total_rape', 0) or 0,
        national_totals.get('total_kidnapping', 0) or 0,
        national_totals.get('total_dowry', 0) or 0,
        national_totals.get('total_assault', 0) or 0,
        national_totals.get('total_cruelty', 0) or 0,
        national_totals.get('total_insult', 0) or 0,
        national_totals.get('total_importation', 0) or 0,
    ]

    context = {
        "dangerous_district": dangerous_district,
        "top_states": top_states,
        "crime_labels": json.dumps(crime_labels),
        "crime_data": json.dumps(crime_data)
    }
    
    return render(request, "home.html", context)


def authView(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST or None)
        if form.is_valid():
            form.save()
            return redirect("base:login")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect('base:login')


@login_required
def state_search(request):
    # Get unique state names and sort alphabetically
    states = CrimeAgainstWomen.objects.values_list('state_ut', flat=True).distinct().order_by('state_ut')
    
    return render(request, "search/state_search.html", {
        "states": states
    })


@login_required
def state_results(request):
    if request.method != "POST":
        return redirect('base:state_search')
    
    state = request.POST.get('state')
    if not state:
        return redirect('base:state_search')
    
    # Get all records for the selected state
    state_records = CrimeAgainstWomen.objects.filter(state_ut=state)
    
    if not state_records.exists():
        # Handle case when no records are found
        return render(request, "search/state_search.html", {
            "states": CrimeAgainstWomen.objects.values_list('state_ut', flat=True).distinct().order_by('state_ut'),
            "error": f"No records found for {state}"
        })
    
    # Calculate aggregate statistics
    total_crimes = state_records.aggregate(Sum('total_crime'))['total_crime__sum']
    rape_count = state_records.aggregate(Sum('rape'))['rape__sum']
    kidnapping_count = state_records.aggregate(Sum('kidnapping_abduction'))['kidnapping_abduction__sum']
    dowry_count = state_records.aggregate(Sum('dowry_deaths'))['dowry_deaths__sum']
    assault_count = state_records.aggregate(Sum('assault_on_women'))['assault_on_women__sum']
    insult_count = state_records.aggregate(Sum('insult_to_modesty'))['insult_to_modesty__sum']
    cruelty_count = state_records.aggregate(Sum('cruelty_by_husband'))['cruelty_by_husband__sum']
    importation_count = state_records.aggregate(Sum('importation_of_girls'))['importation_of_girls__sum']
    
    # Format numbers with commas for better readability
    def format_number(num):
        return "{:,}".format(num) if num is not None else 0
    
    # Calculate percentages
    rape_percent = round((rape_count / total_crimes) * 100, 1) if total_crimes else 0
    kidnapping_percent = round((kidnapping_count / total_crimes) * 100, 1) if total_crimes else 0
    dowry_percent = round((dowry_count / total_crimes) * 100, 1) if total_crimes else 0
    assault_percent = round((assault_count / total_crimes) * 100, 1) if total_crimes else 0
    insult_percent = round((insult_count / total_crimes) * 100, 1) if total_crimes else 0
    cruelty_percent = round((cruelty_count / total_crimes) * 100, 1) if total_crimes else 0
    importation_percent = round((importation_count / total_crimes) * 100, 1) if total_crimes else 0
    
    # Get yearly statistics
    years = state_records.values_list('year', flat=True).distinct().order_by('year')
    year_stats = []
    
    prev_count = 0
    for idx, year in enumerate(years):
        year_count = state_records.filter(year=year).aggregate(Sum('total_crime'))['total_crime__sum']
        
        # Calculate percentage change
        if idx > 0:
            change = round(((year_count - prev_count) / prev_count) * 100, 1) if prev_count else 0
        else:
            change = 0
            
        year_stats.append({
            'year': year,
            'count': format_number(year_count),
            'change': change
        })
        
        prev_count = year_count
    
    # Get district statistics
    districts = state_records.values_list('district', flat=True).distinct().order_by('district')
    district_stats = []
    
    for district in districts:
        district_records = state_records.filter(district=district)
        district_stats.append({
            'name': district,
            'total': format_number(district_records.aggregate(Sum('total_crime'))['total_crime__sum']),
            'rape': format_number(district_records.aggregate(Sum('rape'))['rape__sum']),
            'kidnapping': format_number(district_records.aggregate(Sum('kidnapping_abduction'))['kidnapping_abduction__sum']),
            'dowry': format_number(district_records.aggregate(Sum('dowry_deaths'))['dowry_deaths__sum']),
            'assault': format_number(district_records.aggregate(Sum('assault_on_women'))['assault_on_women__sum']),
            'cruelty': format_number(district_records.aggregate(Sum('cruelty_by_husband'))['cruelty_by_husband__sum'])
        })
    
    context = {
        'state': state,
        'total_crimes': format_number(total_crimes),
        'record_count': format_number(state_records.count()),
        'year_count': years.count(),
        'rape_count': format_number(rape_count),
        'rape_percent': rape_percent,
        'kidnapping_count': format_number(kidnapping_count),
        'kidnapping_percent': kidnapping_percent,
        'dowry_count': format_number(dowry_count),
        'dowry_percent': dowry_percent,
        'assault_count': format_number(assault_count),
        'assault_percent': assault_percent,
        'insult_count': format_number(insult_count),
        'insult_percent': insult_percent,
        'cruelty_count': format_number(cruelty_count),
        'cruelty_percent': cruelty_percent,
        'importation_count': format_number(importation_count),
        'importation_percent': importation_percent,
        'year_stats': year_stats,
        'district_stats': district_stats
    }
    
    return render(request, "search/state_results.html", context)