class Pagination:
    def __init__(self, items, page, per_page):
        self.items = items
        self.page = page
        self.per_page = per_page
        self.total = len(items)
        
        # Calculate total pages
        self.total_pages = int((self.total + per_page - 1) / per_page)
        
        # Get current page items
        start = (page - 1) * per_page
        end = start + per_page
        self.current_items = items[start:end]
        
        # Add showing start and end for display
        self.showing_start = start + 1 if self.total > 0 else 0
        self.showing_end = min(end, self.total)
        self.total_products = self.total
        
    @property
    def has_prev(self):
        return self.page > 1
        
    @property
    def has_next(self):
        return self.page < self.total_pages
        
    @property
    def prev_num(self):
        return self.page - 1 if self.has_prev else None
        
    @property
    def next_num(self):
        return self.page + 1 if self.has_next else None
    
    def iter_pages(self, left_edge=2, left_current=2, right_current=3, right_edge=2):
        """Iterator for page numbers to show in pagination"""
        last = 0
        for num in range(1, self.total_pages + 1):
            if (num <= left_edge or
                (num > self.page - left_current - 1 and
                 num < self.page + right_current) or
                num > self.total_pages - right_edge):
                if last + 1 != num:
                    yield None
                yield num
                last = num 