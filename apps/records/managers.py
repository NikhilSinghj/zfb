from django.db import models
from .querysets import FinancialRecordQuerySet


class FinancialRecordManager(models.Manager):
    def get_queryset(self):
        return FinancialRecordQuerySet(self.model, using=self._db)
    
    def active(self):
        return self.get_queryset().active()

    def all_with_deleted(self):
        return FinancialRecordQuerySet(self.model, using=self._db).all()

    def deleted_only(self):
        return FinancialRecordQuerySet(self.model, using=self._db).deleted()