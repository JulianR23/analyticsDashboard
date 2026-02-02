"""
Pagination classes for the Dashboard Analytics API.
"""
from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination configuration.
    
    - Default page size: 20 items
    - Max page size: 100 items
    - Client can customize via 'page_size' query parameter
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100
    page_query_param = 'page'
