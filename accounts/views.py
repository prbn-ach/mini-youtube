from django.shortcuts import render,redirect
from django.contrib.auth import login 
from django.views import View 
from .forms import RegistrationForm


# Create your views here.
from .forms import RegistrationForm, ProfileUpdateForm
from mini_yt.models import UserProfile

class RegisterView(View):
    def get(self, request):
        user_form = RegistrationForm()
        profile_form = ProfileUpdateForm()
        return render(request, "registration/register.html", {
            "user_form": user_form, 
            "profile_form": profile_form
        })

    def post(self, request):
        # request.POST handles text; request.FILES handles the image
        user_form = RegistrationForm(request.POST)
        profile_form = ProfileUpdateForm(request.POST, request.FILES)

        if user_form.is_valid() and profile_form.is_valid():
            # Save the User first
            user = user_form.save()
            
            # Create profile object but don't save to DB yet
            profile = profile_form.save(commit=False)
            
            # Manually link the profile to the user we just created
            profile.channel_name = user 
            profile.save() 
            
            login(request, user)
            return redirect("explore")
        
        return render(request, "registration/register.html", {
            "user_form": user_form, 
            "profile_form": profile_form
        })