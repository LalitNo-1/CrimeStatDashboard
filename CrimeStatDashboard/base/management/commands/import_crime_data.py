from django.core.management.base import BaseCommand
from base.models import CrimeAgainstWomen
import pandas as pd

class Command(BaseCommand):
    help = 'Import crime statistics from CSV'

    def handle(self, *args, **kwargs):
        file_path = '/Users/aayushsharda/Documents/CrimeStatDashboard/DATASET_DBMS/CRIME_WOMEN_2001-2012.csv'
        
        try:
            df = pd.read_csv(file_path)
            self.stdout.write(self.style.SUCCESS(f'Successfully read CSV with {len(df)} rows'))
            
            # Print column names to debug
            self.stdout.write(f"CSV columns: {', '.join(df.columns.tolist())}")
            
            counter = 0
            for _, row in df.iterrows():
                CrimeAgainstWomen.objects.create(
                    state_ut=row['STATE/UT'],
                    district=row['DISTRICT'],
                    year=int(row['Year']),
                    rape=int(row['Rape']),
                    kidnapping_abduction=int(row['Kidnapping and Abduction']),
                    dowry_deaths=int(row['Dowry Deaths']),
                    assault_on_women=int(row['Assault on women with intent to outrage her modesty']),
                    insult_to_modesty=int(row['Insult to modesty of Women']),
                    cruelty_by_husband=int(row['Cruelty by Husband or his Relatives']),
                    importation_of_girls=int(row['Importation of Girls']),
                    total_crime=sum([
                        int(row['Rape']), 
                        int(row['Kidnapping and Abduction']), 
                        int(row['Dowry Deaths']), 
                        int(row['Assault on women with intent to outrage her modesty']), 
                        int(row['Insult to modesty of Women']), 
                        int(row['Cruelty by Husband or his Relatives']), 
                        int(row['Importation of Girls'])
                    ])
                )
                counter += 1
                if counter % 100 == 0:
                    self.stdout.write(self.style.SUCCESS(f'Imported {counter} records...'))
            
            self.stdout.write(self.style.SUCCESS(f'Successfully imported {counter} records from CSV!'))
        
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'CSV file not found at: {file_path}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error importing data: {str(e)}')) 