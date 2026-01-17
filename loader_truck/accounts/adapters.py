from allauth.account.adapter import DefaultAccountAdapter
from django.conf import settings


class NoSignupAccountAdapter(DefaultAccountAdapter):    
    def is_open_for_signup(self, request):        
        return False
    
    def clean_password(self, password, user=None):        
        return super().clean_password(password, user)