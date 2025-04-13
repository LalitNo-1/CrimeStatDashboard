from django.db import models

class CrimeAgainstWomen(models.Model):
    state_ut = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    year = models.IntegerField()
    rape = models.IntegerField()
    kidnapping_abduction = models.IntegerField()
    dowry_deaths = models.IntegerField()
    assault_on_women = models.IntegerField()
    insult_to_modesty = models.IntegerField()
    cruelty_by_husband = models.IntegerField()
    importation_of_girls = models.IntegerField()
    total_crime = models.IntegerField()

    def __str__(self):
        return f"{self.state_ut} - {self.district} ({self.year})"