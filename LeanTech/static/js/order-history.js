function sanitizeHTML(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}
function formatDateTime(dateTimeString) {
    if (!dateTimeString) return { date: 'Pending', time: 'Pending' };
    
    const dateTime = new Date(dateTimeString);
    
    const formattedDate = dateTime.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
    
    const formattedTime = dateTime.toLocaleTimeString('en-US', {
        hour: '2-digit', 
        minute: '2-digit',
        hour12: true,
        timeZone: 'UTC'
    });
    
    return { date: formattedDate, time: formattedTime };
}
function confirmDelivery(orderId) {
    const deliveryDialog = document.getElementById('deliveryDialog');
    const confirmBtn = document.getElementById('confirmDeliveryBtn');
    const cancelBtn = document.getElementById('cancelDeliveryBtn');

    deliveryDialog.style.display = 'flex';

    confirmBtn.onclick = () => {
        deliveryDialog.style.display = 'none';
        markOrderAsCompleted(orderId);
    };

    cancelBtn.onclick = () => {
        deliveryDialog.style.display = 'none';
    };
}
function markOrderAsCompleted(orderId) {
    fetch(`/mark_completed/${orderId}`, {  // Changed from /seller-page/mark_as_completed/
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            updateOrderStatusUI(orderId);
            alert('Order marked as completed successfully!');
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } else {
            alert(data.message || 'Failed to mark order as completed');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('An error occurred while updating the order status');
    });
}
function confirmCancel(orderId) {
    const initialDialog = document.getElementById('confirmDialog');
    const reasonDialog = document.getElementById('reasonDialog');
    const confirmBtn = document.getElementById('confirmBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    const submitReasonBtn = document.getElementById('submitReasonBtn');
    const cancelReasonBtn = document.getElementById('cancelReasonBtn');

    // Show first confirmation dialog
    initialDialog.style.display = 'flex';

    confirmBtn.onclick = () => {
        // Hide first dialog and show reason dialog
        initialDialog.style.display = 'none';
        reasonDialog.style.display = 'flex';
    };

    cancelBtn.onclick = () => {
        initialDialog.style.display = 'none';
    };

    submitReasonBtn.onclick = () => {
        const selectedReason = document.querySelector('input[name="cancelReason"]:checked');
        if (!selectedReason) {
            alert('Please select a reason for cancellation');
            return;
        }
        reasonDialog.style.display = 'none';
        cancelOrder(orderId, selectedReason.value);
    };

    cancelReasonBtn.onclick = () => {
        reasonDialog.style.display = 'none';
        initialDialog.style.display = 'flex';
    };
}
function cancelOrder(orderId, reason) {
    fetch(`/cancel_order/${orderId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ reason: reason })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            updateOrderStatusUI(orderId, 'Cancelled');
            alert('Order cancelled successfully!');
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } else {
            alert(data.message || 'Failed to cancel order');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('An error occurred while cancelling the order');
    });
}
function updateOrderStatusUI(orderId, status = 'Completed') {
    // Update order history table
    const orderRow = document.querySelector(`tr[data-order-id="${orderId}"]`);
    if (orderRow) {
        const statusCell = orderRow.querySelector('td:nth-child(5)');
        if (statusCell) {
            statusCell.textContent = 'Completed';
        }
    }
    // Update modal status
    const modalStatus = document.getElementById('modalStatus');
    if (modalStatus) {
        modalStatus.textContent = 'Completed';
    }
    // Update tracking steps
    const stepDelivered = document.getElementById('stepDelivered');
    if (stepDelivered) {
        stepDelivered.classList.add('completed');
        stepDelivered.style.cursor = 'default';
        stepDelivered.classList.remove('clickable');
        stepDelivered.onclick = null;
    }
    // Update progress bar
    const trackLineFilled = document.getElementById('trackLineFilled');
    if (trackLineFilled) {
        trackLineFilled.style.width = '100%';
    }
    // Add completion entry to updates table
    const updatesTableBody = document.querySelector('.updates-table tbody');
    if (updatesTableBody) {
        const now = new Date();
        const formattedDate = now.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
        const formattedTime = now.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit',
            hour12: true
        });
        
        const newRow = document.createElement('tr');
        newRow.innerHTML = `
            <td>${formattedDate}</td>
            <td>${formattedTime}</td>
            <td>Order has been delivered and confirmed by customer</td>
        `;
        updatesTableBody.appendChild(newRow);
    }
    // Add cancellation entry to updates table if status is 'Cancelled'
    if (status === 'Cancelled') {
        const updatesTableBody = document.querySelector('.updates-table tbody');
        if (updatesTableBody) {
            const now = new Date();
            const formattedDate = now.toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'long',
                day: 'numeric'
            });
            const formattedTime = now.toLocaleTimeString('en-US', {
                hour: '2-digit',
                minute: '2-digit',
                hour12: true
            });
            
            const newRow = document.createElement('tr');
            newRow.innerHTML = `
                <td>${formattedDate}</td>
                <td>${formattedTime}</td>
                <td>Order has been cancelled by customer</td>
            `;
            updatesTableBody.appendChild(newRow);
        }
    }
}
let popperInstance = null;
function openOrderModal(order) {
    console.log('Order details:', order); // Debug log
    
    const productImage = document.getElementById('modalProductImage');
    if (order.product_picture) {
        // Try multiple possible paths
        const possiblePaths = [
            `/static/img/${order.product_picture}`,
            `/static/product_pic/${order.product_picture}`,
            `/static/uploads/profile_image/${order.product_picture}`,
            `/${order.product_picture}`,
            order.product_picture
        ];

        // Function to check if image exists
        const checkImage = (path) => {
            return new Promise((resolve) => {
                const img = new Image();
                img.onload = () => resolve(true);
                img.onerror = () => resolve(false);
                img.src = path;
            });
        };

        // Try each path until we find one that works
        (async () => {
            for (const path of possiblePaths) {
                if (await checkImage(path)) {
                    productImage.src = path;
                    console.log('Found working image path:', path);
                    break;
                }
            }
            // If no path works, use a fallback
            if (!productImage.src) {
                productImage.src = '/static/images/no-image.png';
                productImage.classList.add('no-image');
            }
        })();
    } else {
        productImage.src = '/static/images/no-image.png';
        productImage.classList.add('no-image');
    }

    // Basic modal information
    document.getElementById('modalProductName').textContent = sanitizeHTML(order.product_name);
    document.getElementById('modalBrandname').textContent = sanitizeHTML(order.brandname);
    document.getElementById('modalOrderId').textContent = '#' + order.order_id;
    document.getElementById('modalPaymentMethod').textContent = sanitizeHTML(order.payment_method);
    const newUrl = `/my-account/orders/${order.order_id}/${order.product_name.toLowerCase().replace(/ /g, '-')}`;
    window.history.pushState({}, '', newUrl);
    
    // Order date and shipping details
    const placedOrderDateTime = formatDateTime(order.place_order_date);
    document.getElementById('modalPlacedOrder').textContent = placedOrderDateTime.date;
    
    const shippingDetails = order.shipping_details;
    const address = `${sanitizeHTML(shippingDetails.street)}, ${sanitizeHTML(shippingDetails.barangay)}, 
    ${sanitizeHTML(shippingDetails.city)}, ${sanitizeHTML(shippingDetails.province)} ${sanitizeHTML(shippingDetails.postcode)}`;
    document.getElementById('modalShippingAddress').textContent = address;
    
    // Order details
    document.getElementById('modalPrice').textContent = order.price;
    document.getElementById('modalQuantity').textContent = order.quantity;
    document.getElementById('modalTotal').textContent = (order.total).toFixed(2);
    document.getElementById('modalStatus').textContent = sanitizeHTML(order.status);
    // Set up delivered step behavior
    const deliveredStep = document.getElementById('stepDelivered');
    const popup = deliveredStep.querySelector('.popup');
    deliveredStep.style.cursor = 'default';
    deliveredStep.classList.remove('clickable');
    deliveredStep.onclick = null;
    if (popperInstance) {
        popperInstance.destroy();
    }
    // Make delivered step clickable only if status is "For Delivery"
    if (order.status === 'For Delivery') {
        deliveredStep.style.cursor = 'pointer';
        deliveredStep.classList.add('clickable');
        deliveredStep.onclick = () => confirmDelivery(order.order_id);
        popperInstance = Popper.createPopper(deliveredStep, popup, {
            placement: 'top',
            modifiers: [
                {
                    name: 'offset',
                    options: {
                        offset: [0, 10],
                    },
                },
                {
                    name: 'preventOverflow',
                    options: {
                        padding: 10,
                    },
                }
            ],
        });
        popup.setAttribute('data-show', '');
    } else {
        deliveredStep.style.cursor = 'default';
        deliveredStep.classList.remove('clickable');
        deliveredStep.onclick = null;
        if (popup) {
            popup.removeAttribute('data-show');
        }
    }
    
    // Set up pending step behavior for cancellation
    const pendingStep = document.getElementById('stepPending');
    const cancelPopup = pendingStep.querySelector('.popup');
    pendingStep.style.cursor = 'default';
    pendingStep.classList.remove('clickable');
    pendingStep.onclick = null;
    
    // Make pending step clickable only if status is "Pending"
    if (order.status === 'Pending') {
        pendingStep.style.cursor = 'pointer';
        pendingStep.classList.add('clickable');
        pendingStep.onclick = () => confirmCancel(order.order_id);
        
        // Initialize Popper for cancel popup
        if (popperInstance) {
            popperInstance.destroy();
        }
        popperInstance = Popper.createPopper(pendingStep, cancelPopup, {
            placement: 'top',
            modifiers: [
                {
                    name: 'offset',
                    options: {
                        offset: [0, 10],
                    },
                },
                {
                    name: 'preventOverflow',
                    options: {
                        padding: 10,
                    },
                }
            ],
        });
        cancelPopup.setAttribute('data-show', '');
    } else {
        pendingStep.style.cursor = 'default';
        pendingStep.classList.remove('clickable');
        pendingStep.onclick = null;
        if (cancelPopup) {
            cancelPopup.removeAttribute('data-show');
        }
    }
    
    // Progress tracking
    const steps = ['Pending', 'To Ship', 'Shipped', 'For Delivery', 'Delivered'];
    const statusPercentages = {
        'Pending': 0,
        'To Ship': 26,
        'Shipped': 50,
        'Picked up by Courier': 50,
        'Arrived at Logistics Hub': 50,
        'For Delivery': 74,
        'Delivered': 100,
        'Completed': 100,
        'Cancelled': 100,
        'Cancellation Declined': 0  // Return to original status
    };
    const orderStatus = (order.status === 'Picked up by Courier' || order.status === 'Arrived at Logistics Hub') 
        ? 'Shipped' : (order.status === 'Completed' ? 'Delivered' : order.status);
    // Reset and update steps
    document.querySelectorAll('.track-step').forEach(step => {
        step.classList.remove('completed');
        step.querySelector('.step-time').textContent = 'Pending';
    });
    // Update step times
    const stepElements = {
        Pending: { element: document.getElementById('stepPending'), date: order.place_order_date },
        ToShip: { element: document.getElementById('stepToShip'), date: order.order_accepted_date },
        Shipped: { element: document.getElementById('stepShipped'), date: order.order_picked_up_by_courier_date },
        ForDelivery: { element: document.getElementById('stepForDelivery'), date: order.order_fordelivery_date },
        Delivered: { element: document.getElementById('stepDelivered'), date: order.completed_at }
    };
    Object.values(stepElements).forEach(({ element, date }) => {
        if (date) {
            const dateTime = formatDateTime(date);
            element.querySelector('.step-time').textContent = dateTime.time;
        }
    });
    // Set progress
    const fillWidth = statusPercentages[orderStatus] || 5;
    for (let i = 0; i <= steps.indexOf(orderStatus); i++) {
        const step = document.getElementById(`step${steps[i].replace(/\s/g, '')}`);
        if (step) step.classList.add('completed');
    }
    document.getElementById('trackLineFilled').style.width = fillWidth + '%';
    // Update status table
    updateStatusTable(order);
    // Show modal
    document.getElementById('modalOverlay').style.display = 'flex';
    document.body.style.overflow = 'hidden';
    
    updateTrackVisibility(order);
}
function updateStatusTable(order) {
    const updatesTableBody = document.querySelector('.updates-table tbody');
    updatesTableBody.innerHTML = '';
    const updateSequence = {
        'Pending': [
            [order.place_order_date, 'Order placed']
        ],
        'To Ship': [
            [order.place_order_date, 'Order placed'],
            [order.order_accepted_date, 'The order is being prepared to ship']
        ],
        'Picked up by Courier': [
            [order.place_order_date, 'Order placed'],
            [order.order_accepted_date, 'The order is being prepared to ship'],
            [order.order_picked_up_by_courier_date, 'The order picked up by the courier']
        ],
        'Arrived at Logistics Hub': [
            [order.place_order_date, 'Order placed'],
            [order.order_accepted_date, 'The order is being prepared to ship'],
            [order.order_picked_up_by_courier_date, 'The order picked up by the courier'],
            [order.order_arrived_at_logistics_date, 'The order arrived at the logistics']
        ],
        'For Delivery': [
            [order.place_order_date, 'Order placed'],
            [order.order_accepted_date, 'The order is being prepared to ship'],
            [order.order_picked_up_by_courier_date, 'The order picked up by the courier'],
            [order.order_arrived_at_logistics_date, 'The order arrived at the logistics'],
            [order.order_fordelivery_date, 'The order is now ready for delivery']
        ],
        'Completed': [
            [order.place_order_date, 'Order placed'],
            [order.order_accepted_date, 'The order is being prepared to ship'],
            [order.order_picked_up_by_courier_date, 'The order picked up by the courier'],
            [order.order_arrived_at_logistics_date, 'The order arrived at the logistics'],
            [order.order_fordelivery_date, 'The order is now ready for delivery'],
            [order.completed_at, 'Order has been delivered and confirmed by customer']
        ],
        'Pending Cancellation': [
            [order.place_order_date, 'Order placed'],
            [order.cancellation_requested_date, 'Cancellation requested - Pending seller approval']
        ],
        'Cancelled': [
            [order.place_order_date, 'Order placed'],
            [order.cancellation_requested_date, 'Cancellation requested'],
            [order.cancellation_updated_date, `Order cancelled - ${order.cancellation_reason}`]
        ],
        'Cancellation Declined': [
            [order.place_order_date, 'Order placed'],
            [order.cancellation_requested_date, 'Cancellation requested'],
            [order.cancellation_updated_date, `Cancellation declined - ${order.cancellation_reason}`]
        ]
    };
    
    // Ensure we get the correct sequence based on status
    const currentSequence = order.status === 'Completed' 
        ? updateSequence['Completed'] 
        : (updateSequence[order.status] || []);
    
    // Add rows for updates
    currentSequence.forEach(([date, description]) => {
        // Always show the delivery confirmation for Completed status
        if (date || (order.status === 'Completed' && description === 'Order has been delivered and confirmed by customer')) {
            const formattedDateTime = date ? formatDateTime(date) : {
                date: new Date().toLocaleDateString('en-US', {
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                }),
                time: new Date().toLocaleTimeString('en-US', {
                    hour: '2-digit',
                    minute: '2-digit',
                    hour12: true
                })
            };
            updatesTableBody.innerHTML += `
                <tr>
                    <td>${formattedDateTime.date}</td>
                    <td>${formattedDateTime.time}</td>
                    <td>${description}</td>
                </tr>
            `;
        }
    });
}
function closeModal() {
    document.getElementById('modalOverlay').style.display = 'none';
    document.body.style.overflow = 'auto';
    const newUrl = "{{ url_for('views.order_history') }}"; // You may want to pass this URL differently if needed
    window.history.pushState({}, '', newUrl);
}
// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('modalOverlay').addEventListener('click', function(event) {
        if (event.target === this) {
            closeModal();
        }
    });
    
    // Optional: Add escape key listener
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape' && document.getElementById('modalOverlay').style.display === 'block') {
            closeModal();
        }
    });
});
function updateTrackVisibility(order) {
    const regularTrack = document.querySelector('.progress-track');
    const cancellationTrack = document.querySelector('.cancellation-progress-track');
    
    if (order.status === 'Pending Cancellation' || order.status === 'Cancelled') {
        regularTrack.classList.add('hidden');
        cancellationTrack.classList.add('visible');
        updateCancellationProgress(order);
    } else {
        regularTrack.classList.remove('hidden');
        cancellationTrack.classList.remove('visible');
    }
}

function updateCancellationProgress(order) {
    const cancellationSteps = {
        'Pending Cancellation': 50,
        'Processing': 50,
        'Cancelled': 100
    };

    // Update progress line
    const fillWidth = cancellationSteps[order.status] || 0;
    document.getElementById('cancellationTrackLineFilled').style.width = fillWidth + '%';

    // Update step statuses
    const stepCancellationRequested = document.getElementById('stepCancellationRequested');
    const stepCancellationProcessing = document.getElementById('stepCancellationProcessing');
    const stepCancellationComplete = document.getElementById('stepCancellationComplete');

    // Reset all steps
    [stepCancellationRequested, stepCancellationProcessing, stepCancellationComplete].forEach(step => {
        step.classList.remove('completed', 'declined');
    });

    // Update for Pending Cancellation status
    if (order.status === 'Pending Cancellation') {
        stepCancellationRequested.classList.add('completed');
        stepCancellationProcessing.classList.add('completed');
        
        // Set the time for cancellation request
        const requestTime = formatDateTime(order.cancellation_requested_date || new Date()).time;
        document.getElementById('cancellationRequestedTime').textContent = requestTime;
        document.getElementById('cancellationProcessingTime').textContent = requestTime;
    }
    // Update for Cancelled status
    else if (order.status === 'Cancelled') {
        stepCancellationRequested.classList.add('completed');
        stepCancellationProcessing.classList.add('completed');
        stepCancellationComplete.classList.add('completed');
        
        const requestTime = formatDateTime(order.cancellation_requested_date).time;
        const updateTime = formatDateTime(order.cancellation_updated_date).time;
        
        document.getElementById('cancellationRequestedTime').textContent = requestTime;
        document.getElementById('cancellationProcessingTime').textContent = requestTime;
        document.getElementById('cancellationCompleteTime').textContent = updateTime;
    }
    // Update for Declined status
    else if (order.status === 'Cancellation Declined') {
        stepCancellationRequested.classList.add('completed');
        stepCancellationProcessing.classList.add('completed');
        stepCancellationComplete.classList.add('declined');
        
        const requestTime = formatDateTime(order.cancellation_requested_date).time;
        const updateTime = formatDateTime(order.cancellation_updated_date).time;
        
        document.getElementById('cancellationRequestedTime').textContent = requestTime;
        document.getElementById('cancellationProcessingTime').textContent = requestTime;
        document.getElementById('cancellationCompleteTime').textContent = updateTime;
    }
}