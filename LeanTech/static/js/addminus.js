document.addEventListener('DOMContentLoaded', function () {
    // Select all rows in the cart
    const cartRows = document.querySelectorAll('tbody tr');

    // Loop through each row
    cartRows.forEach(row => {
        const decreaseButton = row.querySelector('.decrease');
        const increaseButton = row.querySelector('.increase');
        const quantityInput = row.querySelector('.quantity-input');
        const priceCell = row.querySelector('.price');
        const totalCell = row.querySelector('.total');

        // Get the price of the product from the price cell (without the $ symbol)
        const price = parseFloat(priceCell.innerText.replace('$', ''));

        // Function to update the total based on the quantity
        function updateTotal() {
            const quantity = parseInt(quantityInput.value);
            const total = (price * quantity).toFixed(2);
            totalCell.innerText = `$${total}`;
        }

        // Event listener for decreasing quantity
        decreaseButton.addEventListener('click', () => {
            let quantity = parseInt(quantityInput.value);
            if (quantity > 1) { // Ensure quantity doesn't go below 1
                quantityInput.value = quantity - 1;
                updateTotal();
            }
        });

        // Event listener for increasing quantity
        increaseButton.addEventListener('click', () => {
            let quantity = parseInt(quantityInput.value);
            quantityInput.value = quantity + 1;
            updateTotal();
        });
    });
});
