"""Views for accounts app."""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from django.views.generic import TemplateView
from .forms import PatientRegisterForm, CustomLoginForm, UserProfileForm, UserUpdateForm
from .models import UserProfile


class PatientRegisterView(View):
    """Public registration — creates patient accounts only."""
    template_name = 'registration/register.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = PatientRegisterForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        post_data = request.POST.copy()
        
        # Map html password fields to Django expected UserCreationForm fields
        if 'password' in post_data:
            post_data['password1'] = post_data['password']
        if 'confirm_password' in post_data:
            post_data['password2'] = post_data['confirm_password']
            
        # Split Full Name (first_name field in html) into first and last name
        full_name = post_data.get('first_name', '').strip()
        if full_name:
            parts = full_name.split(' ', 1)
            post_data['first_name'] = parts[0]
            post_data['last_name'] = parts[1] if len(parts) > 1 else ''
        else:
            post_data['last_name'] = ''

        form = PatientRegisterForm(post_data)
        if form.is_valid():
            user = form.save()
            
            # Save additional profile details
            profile = user.profile
            profile.phone = request.POST.get('phone', '')
            dob_str = request.POST.get('date_of_birth', '')
            if dob_str:
                profile.date_of_birth = dob_str
            profile.save()
            
            login(request, user)
            messages.success(request, f'Welcome to MediCare+, {user.first_name}! Your account has been created.')
            return redirect('dashboard')
        return render(request, self.template_name, {'form': form})


class CustomLoginView(View):
    """Login view supporting all roles."""
    template_name = 'registration/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = CustomLoginForm(request)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        return render(request, self.template_name, {'form': form})


class CustomLogoutView(View):
    """POST-only logout for CSRF safety."""
    def post(self, request):
        logout(request)
        messages.info(request, 'You have been signed out.')
        return redirect('login')

    def get(self, request):
        # Allow GET for convenience in dev
        logout(request)
        return redirect('login')


class ProfileView(LoginRequiredMixin, View):
    """View and update user profile."""
    template_name = 'accounts/profile.html'

    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile)
        return render(request, self.template_name, {
            'user_form': user_form,
            'profile_form': profile_form,
        })

    def post(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('profile')
        return render(request, self.template_name, {
            'user_form': user_form,
            'profile_form': profile_form,
        })
