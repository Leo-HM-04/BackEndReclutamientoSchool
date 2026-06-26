import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
import django
django.setup()

from apps.profiles.models import Profile
from apps.candidates.models import CandidateProfile

p = Profile.objects.first()
if p:
    print('Profile OK, id:', p.id)
    attrs = ['is_remote','is_hybrid','salary_range','years_experience',
             'position_description','additional_requirements','completed_at',
             'location_city','location_state','salary_min','salary_max',
             'salary_currency','salary_period','education_level','department',
             'number_of_positions','technical_skills','soft_skills','languages',
             'benefits']
    for a in attrs:
        try:
            v = getattr(p, a)
            print(f'  {a}: OK ({type(v).__name__})')
        except Exception as e:
            print(f'  {a}: ERROR - {e}')

print('\nCandidateProfile status constants:')
for s in ['STATUS_APPLIED','STATUS_SCREENING','STATUS_SHORTLISTED',
          'STATUS_INTERVIEWED','STATUS_OFFERED','STATUS_ACCEPTED','STATUS_REJECTED']:
    print(f'  {s}:', getattr(CandidateProfile, s, 'MISSING'))

# Try calling profile_report directly
print('\nTesting profile_report view...')
from django.test import RequestFactory
from django.contrib.auth import get_user_model
from apps.accounts.director_views import profile_report
import traceback

User = get_user_model()
user = User.objects.filter(role__in=['director','admin']).first()
if user and p:
    factory = RequestFactory()
    request = factory.get(f'/api/director/reports/profile/{p.id}/')
    request.user = user
    try:
        response = profile_report(request, profile_id=str(p.id))
        print('Response status:', response.status_code)
    except Exception as e:
        print('Exception:', type(e).__name__, str(e))
        traceback.print_exc()
else:
    print('No director user or profile found')
