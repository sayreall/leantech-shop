class NotificationManager {
    constructor(isSeller = false) {
        this.isSeller = isSeller;
        this.container = document.querySelector('.notifications-list');
        this.badge = document.querySelector('.notification-badge');
        this.allNotifications = []; // Store all notifications
        this.currentFilter = 'all'; // Track current filter state
        this.viewAllButton = document.querySelector('.view-all');
        
        if (this.container) {
            this.setupEventListeners();
            this.startPolling();
        }
    }

    setupEventListeners() {
        // Add filter buttons event listeners
        const filterButtons = document.querySelectorAll('.filter-button');
        filterButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                // Remove active class from all buttons
                filterButtons.forEach(btn => btn.classList.remove('active'));
                // Add active class to clicked button
                e.target.classList.add('active');
                
                // Set filter and update display
                this.currentFilter = e.target.classList.contains('unread') ? 'unread' : 'all';
                this.filterNotifications();
            });
        });

        // Existing click event listener for notifications
        this.container.addEventListener('click', async (e) => {
            const notificationItem = e.target.closest('.notification-item');
            if (!notificationItem) return;

            const notificationId = notificationItem.dataset.id;
            const orderId = notificationItem.dataset.orderId;
            const productName = notificationItem.dataset.productName;
            const notificationType = notificationItem.dataset.notificationType;
            
            if (!notificationId) return;

            try {
                // Mark as read
                const response = await fetch(`/mark-notification-read/${notificationId}`, {
                    method: 'POST'
                });
                const data = await response.json();
                
                if (data.success) {
                    notificationItem.classList.remove('unread');
                    this.checkNotifications(); // Refresh notification count
                    
                    // Close notification dropdown if it exists
                    const dropdown = document.getElementById('notification-dropdown');
                    if (dropdown) {
                        dropdown.style.display = 'none';
                    }
                    
                    // Determine redirect URL based on notification type
                    let redirectUrl;
                    if (notificationType === 'seller_registration_approve' || 
                        notificationType === 'seller_registration_reject') {
                        redirectUrl = '/my-account/become-a-seller';
                    } else {
                        // Default order-related redirect
                        const formattedProductName = productName ? productName.toLowerCase().replace(/ /g, '-') : '';
                        redirectUrl = `/my-account/orders/${orderId}/${formattedProductName}`;
                    }
                    
                    // Navigate to appropriate page
                    window.location.href = redirectUrl;
                }
            } catch (error) {
                console.error('Error marking notification as read:', error);
            }
        });

        // Add view-all button event listener
        if (this.viewAllButton) {
            this.viewAllButton.addEventListener('click', async (e) => {
                // Mark all notifications as read before navigating
                try {
                    const response = await fetch('/mark-all-notifications-read', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        }
                    });
                    
                    if (response.ok) {
                        // Update UI to reflect all notifications are read
                        const unreadNotifications = document.querySelectorAll('.notification-item.unread');
                        unreadNotifications.forEach(notification => {
                            notification.classList.remove('unread');
                        });
                        
                        // Update badge count
                        this.updateBadgeCount(0);
                        
                        // Continue with the original navigation
                        window.location.href = this.viewAllButton.href;
                    }
                } catch (error) {
                    console.error('Error marking notifications as read:', error);
                    // Still navigate even if marking as read fails
                    window.location.href = this.viewAllButton.href;
                }
            });
        }
    }

    filterNotifications() {
        const filteredNotifications = this.currentFilter === 'unread' 
            ? this.allNotifications.filter(notification => !notification.is_read)
            : this.allNotifications;
            
        this.updateNotifications(filteredNotifications);
    }

    async checkNotifications() {
        try {
            const context = this.isSeller ? 'seller' : 'customer';
            const response = await fetch(`/get-notifications?context=${context}`);
            const data = await response.json();
            
            if (data.notifications) {
                this.allNotifications = data.notifications; // Store all notifications
                this.filterNotifications(); // Apply current filter
                this.updateBadge(data.unread_count);
                
                // Update unread count in filter button
                const unreadButton = document.querySelector('.filter-button.unread');
                if (unreadButton) {
                    const unreadCount = data.notifications.filter(n => !n.is_read).length;
                    unreadButton.textContent = `Unread (${unreadCount})`;
                }
            }
        } catch (error) {
            console.error('Error fetching notifications:', error);
        }
    }

    updateNotifications(notifications) {
        // Clear existing notifications
        this.container.innerHTML = '';
        
        // Group notifications by date
        const grouped = this.groupByDate(notifications);
        
        // Add notifications by group
        for (const [date, items] of Object.entries(grouped)) {
            this.addDateSeparator(date);
            items.forEach(notification => {
                const notificationElement = this.createNotificationElement(notification);
                this.container.appendChild(notificationElement);
            });
        }
    }

    createNotificationElement(notification) {
        const div = document.createElement('div');
        div.className = `notification-item ${notification.is_read ? '' : 'unread'}`;
        div.dataset.id = notification.id;
        div.dataset.orderId = notification.order_id;
        div.dataset.productName = notification.product_name;
        div.dataset.notificationType = notification.notification_type;

        let statusClass = this.isSeller ? notification.notification_type : this.getNotificationStatusClass(notification);

        if (this.isSeller) {
            // Original seller notification layout
            div.innerHTML = `
                <div class="notification-icon ${statusClass}">
                    ${this.getNotificationIcon(notification)}
                </div>
                <div class="notification-content">
                    <div class="notification-title">${this.getNotificationTitle(notification)}</div>
                    <div class="notification-description">${this.getDescription(notification)}</div>
                </div>
                <div class="notification-time">
                    ${this.formatTime(notification.created_at)}
                </div>
            `;
        } else {
            // Customer notification layout with proper formatting
            div.innerHTML = `
                <div class="notification-icon ${statusClass}">
                    ${this.getNotificationIcon(notification)}
                </div>
                <div class="notification-content">
                    <div class="message">
                        <strong>${this.getNotificationTitle(notification)}</strong>
                        <p>${this.getDescription(notification)}</p>
                        <small>${this.formatTime(notification.created_at)}</small>
                    </div>
                </div>
            `;
        }

        return div;
    }

    getNotificationIcon(notification) {
        if (this.isSeller) {
            switch (notification.notification_type) {
                case 'new_order':
                    return '<i class="fas fa-shopping-bag"></i>';
                case 'product_sold':
                    return '<i class="fas fa-tags"></i>';
                case 'income_update':
                    return '<i class="fas fa-dollar-sign"></i>';
                case 'low_stock':
                    return '<i class="fas fa-exclamation-triangle"></i>';
                case 'cancellation_request':
                    return '<i class="fas fa-ban"></i>';
                default:
                    return '<i class="fas fa-bell"></i>';
            }
        } else {
            // Check both notification_type and status
            switch (notification.notification_type) {
                case 'seller_registration_approve':
                    return '<i class="fas fa-check-circle"></i>';
                case 'seller_registration_reject':
                    return '<i class="fas fa-times-circle"></i>';
                case 'cancellation_response':
                    return '<i class="fas fa-reply"></i>';
                default:
                    // If notification_type doesn't match, check status
                    switch (notification.status) {
                        case 'Pending':
                            return '<i class="fas fa-clock"></i>';
                        case 'Pending Cancellation':
                            return '<i class="fas fa-ban"></i>';
                        case 'To Ship':
                            return '<i class="fas fa-box"></i>';
                        case 'Picked up by Courier':
                            return '<i class="fas fa-truck"></i>';
                        case 'Arrived at Logistics Hub':
                            return '<i class="fas fa-warehouse"></i>';
                        case 'For Delivery':
                            return '<i class="fas fa-shipping-fast"></i>';
                        case 'Completed':
                            return '<i class="fas fa-check-circle"></i>';
                        case 'Order Canceled':
                        case 'Cancelled':
                            return '<i class="fas fa-times-circle"></i>';
                        default:
                            return '<i class="fas fa-bell"></i>';
                    }
            }
        }
    }

    formatTime(timestamp) {
        const date = new Date(timestamp);
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    groupByDate(notifications) {
        const groups = {};
        notifications.forEach(notification => {
            const date = new Date(notification.created_at).toLocaleDateString();
            if (!groups[date]) groups[date] = [];
            groups[date].push(notification);
        });
        return groups;
    }

    addDateSeparator(date) {
        const today = new Date().toLocaleDateString();
        const yesterday = new Date(Date.now() - 86400000).toLocaleDateString();
        
        let dateText = date;
        if (date === today) dateText = 'Today';
        else if (date === yesterday) dateText = 'Yesterday';
        
        this.container.insertAdjacentHTML('beforeend', `
            <div class="date-separator">${dateText}</div>
        `);
    }

    updateBadge(count) {
        if (count > 0) {
            this.badge.textContent = count;
            this.badge.style.display = 'block';
        } else {
            this.badge.style.display = 'none';
        }
    }

    startPolling() {
        if (this.container) {
            this.checkNotifications(); // Initial check
            setInterval(() => this.checkNotifications(), 10000); // Check every 5 seconds
        }
    }

    getNotificationTitle(notification) {
        if (this.isSeller) {
            // Keep existing seller titles
            switch (notification.notification_type) {
                case 'new_order':
                    return 'New Order Received!';
                case 'product_sold':
                    return 'Product Sold!';
                case 'income_update':
                    return 'Income Update';
                case 'low_stock':
                    return 'Low Stock Alert';
                case 'order_canceled':
                    return 'Order Canceled';
                case 'status_update':
                    return 'Order Status Updated';
                case 'cancellation_request':
                    return 'Cancellation Request';
                default:
                    return 'Notification';
            }
        } else {
            // Simplified customer titles
            switch (notification.status) {
                case 'Completed':
                    return `Your Order #${notification.order_id} has been Delivered`;
                case 'To Ship':
                    return `Your Order #${notification.order_id} is Confirmed`;
                case 'Picked up by Courier':
                    return `Order #${notification.order_id} has been Picked Up`;
                case 'Arrived at Logistics Hub':
                    return `Order #${notification.order_id} arrived at Logistics Hub`;
                case 'For Delivery':
                    return `Order #${notification.order_id} is out for Delivery`;
                case 'Order Canceled':
                    return `Order #${notification.order_id} is Canceled`;
                case 'cancellation_response':
                    return 'Cancellation Request Update';
                default:
                    return 'Order Update';
            }
        }
    }

    getDescription(notification) {
        if (this.isSeller) {
            // Keep existing seller descriptions with full details
            switch (notification.notification_type) {
                case 'new_order':
                    return `Order #${notification.order_id} - ${notification.product_name} from ${notification.customer_name}`;
                case 'product_sold':
                    return notification.message;
                case 'income_update':
                    return notification.message;
                case 'low_stock':
                    return notification.message;
                case 'cancellation_request':
                    return `New cancellation request for Order #${notification.order_id}`;
                default:
                    return notification.message || 'No description available';
            }
        } else {
            // Customer notifications
            switch (notification.status) {
                case 'Pending':
                    return `Your order #${notification.order_id} - ${notification.product_name} from ${notification.shop_name} is being processed`;
                case 'Pending Cancellation':
                    return `Your cancellation request for Order #${notification.order_id} - ${notification.product_name} is being reviewed`;
                case 'Completed':
                    return `Your order #${notification.order_id} - ${notification.product_name} from ${notification.shop_name} has been delivered`;
                case 'To Ship':
                    return `Your order #${notification.order_id} - ${notification.product_name} from ${notification.shop_name} is confirmed`;
                case 'Picked up by Courier':
                    return `Your order #${notification.order_id} - ${notification.product_name} from ${notification.shop_name} has been picked up by our courier`;
                case 'Arrived at Logistics Hub':
                    return `Your order #${notification.order_id} - ${notification.product_name} from ${notification.shop_name} has arrived at our logistics hub`;
                case 'For Delivery':
                    return `Your order #${notification.order_id} - ${notification.product_name} from ${notification.shop_name} is out for delivery`;
                case 'Order Canceled':
                case 'Cancelled':
                    return `Your order #${notification.order_id} - ${notification.product_name} from ${notification.shop_name} has been canceled`;
                case 'cancellation_response':
                    return `Your cancellation request for Order #${notification.order_id} - ${notification.product_name} has been ${notification.message}`;
                default:
                    return notification.message || 'Status updated';
            }
        }
    }

    getNotificationStatusClass(notification) {
        // Only used for customer notifications
        if (!this.isSeller) {
            switch (notification.status) {
                case 'Pending':
                    return 'pending'; // Add pending class
                case 'Completed':
                    return 'delivered';
                case 'To Ship':
                    return 'confirmed';
                case 'Picked up by Courier':
                case 'Arrived at Logistics Hub':
                case 'For Delivery':
                    return 'in-progress';
                case 'Order Canceled':
                    return 'canceled';
                case 'cancellation_response':
                    return 'confirmed';
                default:
                    return 'default';
            }
        }
        return notification.notification_type; // Return original type for sellers
    }

    getNotificationClass(notification) {
        // For seller notifications
        if (this.isSeller) {
            switch (notification.notification_type) {
                case 'cancellation_request':
                    return 'pending-cancellation';  // Maps to CSS class
                case 'cancellation_response':
                    return 'cancelled';  // Maps to CSS class
                // ... other cases
                default:
                    return notification.notification_type;
            }
        } 
        // For customer notifications
        else {
            switch (notification.status) {
                case 'Pending':
                    return 'pending';
                case 'To Ship':
                    return 'confirmed';
                case 'Picked up by Courier':
                case 'Arrived at Logistics Hub':
                case 'For Delivery':
                    return 'in-progress';
                case 'Completed':
                    return 'delivered';
                case 'Cancelled':           // Database uses 'Cancelled'
                    return 'cancelled';     // CSS uses 'cancelled'
                case 'Order Canceled':      // From cancellation table
                    return 'cancelled';     // Map to same CSS class
                case 'Pending Cancellation':
                    return 'pending-cancellation';
                default:
                    return 'default';
            }
        }
    }
}

// Initialize based on page context
document.addEventListener('DOMContentLoaded', function() {
    const isSeller = document.querySelector('.seller-dashboard') !== null;
    const notificationManager = new NotificationManager(isSeller);
});