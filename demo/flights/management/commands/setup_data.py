from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Kompletní příprava dat: build_forms (COM -> FORM + DB) a compute_gini."

    def handle(self, *args, **opts):
        call_command("build_forms", stdout=self.stdout, stderr=self.stderr)
        call_command("compute_gini", stdout=self.stdout, stderr=self.stderr)
