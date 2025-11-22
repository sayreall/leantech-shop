document.addEventListener('DOMContentLoaded', function () {
    const decreaseButton = document.getElementById('decrease');
    const increaseButton = document.getElementById('increase');
    const quantityInput = document.getElementById('quantity-input');
    const quantityInputHidden = document.getElementById('quantity-input-hidden');

    // Decrease quantity
    decreaseButton.addEventListener('click', () => {
        let currentValue = parseInt(quantityInput.value);
        if (currentValue > 1) {
            quantityInput.value = currentValue - 1;
            quantityInputHidden.value = quantityInput.value;  // Sync hidden input
        }
    });

    // Increase quantity
    increaseButton.addEventListener('click', () => {
        let currentValue = parseInt(quantityInput.value);
        quantityInput.value = currentValue + 1;
        quantityInputHidden.value = quantityInput.value;  // Sync hidden input
    });
});
