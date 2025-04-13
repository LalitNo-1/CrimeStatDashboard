from django.urls import path, include
from .views import authView, home, logout_view, state_search, state_results
from django.contrib.auth import views as auth_views

urlpatterns = [
 path("", home, name="home"),
 path("signup/", authView, name="authView"),
 path("accounts/", include("django.contrib.auth.urls")),
 path("logout/", logout_view, name="logout"),
 path("state-search/", state_search, name="state_search"),
 path("state-results/", state_results, name="state_results"),
]