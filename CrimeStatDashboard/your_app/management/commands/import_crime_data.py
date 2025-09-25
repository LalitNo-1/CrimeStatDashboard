from django.core.management.base import BaseCommand
from your_app.models import CrimeAgainstWomen
import pandas as pd

class Command(BaseCommand):
    help = 'Import crime statistics from CSV'

    def handle(self, *args, **kwargs):
        file_path = '/Users/aayushsharda/Documents/CrimeStatDashboard/DATASET_DBMS/CRIME_WOMEN_2001-2012.csv'
        df = pd.read_csv(file_path)

        for _, row in df.iterrows():
            CrimeAgainstWomen.objects.create(
                state_ut=row['STATE/UT'],
                district=row['DISTRICT'],
                year=int(row['YEAR']),
                rape=int(row['RAPE']),
                kidnapping_abduction=int(row['KIDNAPPING & ABDUCTION']),
                dowry_deaths=int(row['DOWRY DEATHS']),
                assault_on_women=int(row['ASSAULT ON WOMEN WITH INTENT TO OUTRAGE HER MODESTY']),
                insult_to_modesty=int(row['INSULT TO THE MODESTY OF WOMEN']),
                cruelty_by_husband=int(row['CRUELTY BY HUSBAND OR HIS RELATIVES']),
                importation_of_girls=int(row['IMPORTATION OF GIRLS FROM FOREIGN COUNTRY']),
                total_crime=int(row['TOTAL CRIME AGAINST WOMEN'])
            )

        self.stdout.write(self.style.SUCCESS('CSV data imported successfully!'))