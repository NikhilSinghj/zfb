from django.db import models


class FinancialRecordQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def income(self):
        return self.active().filter(type="income")

    def expenses(self):
        return self.active().filter(type="expense")

    def by_category(self, category):
        return self.active().filter(category=category)

    def by_date_range(self, start_date, end_date):
        return self.active().filter(date__range=[start_date, end_date])

    def by_created_user(self, user):
        return self.active().filter(created_by=user)