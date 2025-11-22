document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('.add-to-cart-form');
    const toast = document.getElementById('toast');
    const closeIcon = document.querySelector('.close');
    const progress = document.querySelector('.progress');
    const quantityInput = document.getElementById('quantity-input');
    const quantityHiddenInput = document.getElementById('quantity-input-hidden');
    
    let timer1, timer2;

    // Quantity buttons
    document.getElementById('decrease').addEventListener('click', function() {
        let value = parseInt(quantityInput.value);
        if (value > 1) {
            quantityInput.value = value - 1;
            quantityHiddenInput.value = value - 1;
        }
    });

    document.getElementById('increase').addEventListener('click', function() {
        let value = parseInt(quantityInput.value);
        quantityInput.value = value + 1;
        quantityHiddenInput.value = value + 1;
    });

    // Update hidden input when quantity changes
    quantityInput.addEventListener('change', function() {
        quantityHiddenInput.value = this.value;
    });

    form.addEventListener('submit', function(e) {
        e.preventDefault();
        
        // Submit the form
        const formData = new FormData(form);
        fetch(form.action, {
            method: 'POST',
            body: formData
        }).then(() => {
            showToast();
        });
    });

    function showToast() {
        clearTimeout(timer1);
        clearTimeout(timer2);
        toast.classList.add('active');
        progress.classList.add('active');

        timer1 = setTimeout(() => {
            toast.classList.remove('active');
        }, 5000);

        timer2 = setTimeout(() => {
            progress.classList.remove('active');
        }, 5300);
    }

    closeIcon.addEventListener('click', () => {
        toast.classList.remove('active');
        
        setTimeout(() => {
            progress.classList.remove('active');
        }, 300);

        clearTimeout(timer1);
        clearTimeout(timer2);
    });
}); 