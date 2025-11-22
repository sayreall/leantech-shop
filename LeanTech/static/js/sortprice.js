document.addEventListener("DOMContentLoaded", function() {
    const sortSelect = document.getElementById('sort-select');
    const productGrid = document.querySelector('.product-grid');

    function sortProducts(order) {
        const products = Array.from(productGrid.querySelectorAll('.product-card'));

        // Filter out out-of-stock products
        const inStockProducts = products.filter(product => {
            const outOfStockBtn = product.querySelector('.out-of-stock');
            return !outOfStockBtn;
        });

        // Sort products based on price
        inStockProducts.sort((a, b) => {
            const priceA = parseFloat(a.querySelector('.discounted').textContent.replace('₱', '').replace(',', ''));
            const priceB = parseFloat(b.querySelector('.discounted').textContent.replace('₱', '').replace(',', ''));

            if (isNaN(priceA) || isNaN(priceB)) {
                console.error('Invalid price found in product cards.');
                return 0;
            }

            return order === 'low-to-high' ? priceA - priceB : priceB - priceA;
        });

        // Clear and repopulate the grid
        productGrid.innerHTML = '';
        inStockProducts.forEach(product => productGrid.appendChild(product));

        // Add out-of-stock products at the end
        products.filter(product => {
            const outOfStockBtn = product.querySelector('.out-of-stock');
            return outOfStockBtn;
        }).forEach(product => productGrid.appendChild(product));
    }

    // Event listener for sort select
    if (sortSelect) {
        sortSelect.addEventListener('change', function() {
            const selectedOption = this.value;
            if (selectedOption === 'Price: Low to High') {
                sortProducts('low-to-high');
            } else if (selectedOption === 'Price: High to Low') {
                sortProducts('high-to-low');
            }
        });
    }
});