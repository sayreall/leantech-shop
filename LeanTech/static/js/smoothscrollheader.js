document.addEventListener('DOMContentLoaded', function() {
    const header = document.querySelector('.main-header');
    const searchSection = document.querySelector('.search-section');
    const productContainer = document.querySelector('.product-container');
    const scrollThreshold = 50;
    
    window.addEventListener('scroll', function() {
        const currentScroll = window.pageYOffset;
        
        if (currentScroll > scrollThreshold) {
            header.classList.add('scrolled');
            searchSection.classList.add('scrolled');
            if (productContainer) {
                productContainer.classList.add('scrolled');
            }
        } else {
            header.classList.remove('scrolled');
            searchSection.classList.remove('scrolled');
            if (productContainer) {
                productContainer.classList.remove('scrolled');
            }
        }
    });
});