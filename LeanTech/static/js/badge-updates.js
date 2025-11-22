document.addEventListener("DOMContentLoaded", function() {
    // Get all badge elements
    const notificationBadge = document.querySelector('#notification-badge');
    const wishlistBadge = document.querySelector('#wishlist-badge');
    const cartBadge = document.querySelector('#cart-badge');

    // Function to update badges
    function updateBadges() {
        fetch('/get-badge-counts')
            .then(response => response.json())
            .then(data => {
                // Update notification badge
                if (notificationBadge) {
                    notificationBadge.textContent = data.notifications;
                    notificationBadge.dataset.count = data.notifications;
                    notificationBadge.style.display = data.notifications > 0 ? 'block' : 'none';
                }

                // Update wishlist badge
                if (wishlistBadge) {
                    wishlistBadge.textContent = data.wishlist;
                    wishlistBadge.dataset.count = data.wishlist;
                    wishlistBadge.style.display = data.wishlist > 0 ? 'block' : 'none';
                }

                // Update cart badge
                if (cartBadge) {
                    cartBadge.textContent = data.cart;
                    cartBadge.dataset.count = data.cart;
                    cartBadge.style.display = data.cart > 0 ? 'block' : 'none';
                }
            })
            .catch(error => console.error('Error updating badges:', error));
    }

    // Update badges every 5 seconds
    setInterval(updateBadges, 5000);

    // Initial update
    updateBadges();
});