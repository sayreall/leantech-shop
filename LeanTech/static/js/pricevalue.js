document.addEventListener("DOMContentLoaded", function() {
    const priceRange = document.getElementById('priceRange');
    const priceValue = document.getElementById('priceValue');
    const productGrid = document.querySelector('.product-grid');

    // Format price with Philippine Peso
    function formatPrice(value) {
        return `₱${Number(value).toLocaleString('en-PH')}`;
    }

    // Update the displayed price value when the range input changes
    priceRange.addEventListener('input', function() {
        priceValue.textContent = formatPrice(this.value);
        filterProducts(this.value);
    });

    // Function to filter products based on the selected price range
    function filterProducts(maxPrice) {
        const products = Array.from(productGrid.querySelectorAll('.product-card'));
        let visibleCount = 0;

        products.forEach(product => {
            const priceText = product.querySelector('.discounted').textContent;
            const price = parseFloat(priceText.replace('₱', '').replace(',', '')); 

            if (price <= maxPrice) {
                product.style.display = 'block';
                visibleCount++;
            } else {
                product.style.display = 'none';
            }
        });

        // Update product count if you have that element
        const productCount = document.querySelector('.showing-products');
        if (productCount) {
            productCount.textContent = `Showing ${visibleCount} Products`;
        }
    }

    // Initial filter with proper formatting
    filterProducts(priceRange.value);
    priceValue.textContent = formatPrice(priceRange.value);
});
