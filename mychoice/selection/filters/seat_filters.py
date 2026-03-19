from django_filters import NumberFilter, FilterSet


class SeatFilters(FilterSet):
    event = NumberFilter(field_name='event', lookup_expr='exact')