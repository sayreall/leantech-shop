document.addEventListener("DOMContentLoaded", function () {
    const sidebar = document.querySelector('.sidebar');

    // Handle tab switching
    document.querySelectorAll('.tab-link').forEach(tabLink => {
        tabLink.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelectorAll('.tab-link').forEach(link => link.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
            this.classList.add('active');
            const tabId = this.getAttribute('data-tab');
            document.getElementById(tabId)?.classList.add('active');
        });
    });

    // Handle dropdown toggle for Orders and Cancellation
    document.querySelectorAll('.dropdown-toggle').forEach(toggle => {
        toggle.addEventListener('click', function (e) {
            e.preventDefault();
            const parentLi = this.parentElement;
            const submenu = this.nextElementSibling;
            const arrow = this.querySelector('.fas.fa-chevron-down');

            parentLi.classList.toggle('open');
            if (parentLi.classList.contains('open')) {
                submenu.style.display = 'block';
                submenu.style.height = submenu.scrollHeight + 'px';
                arrow.classList.add('rotate');
            } else {
                submenu.style.height = '0';
                setTimeout(() => submenu.style.display = 'none', 300);
                arrow.classList.remove('rotate');
            }
            sidebar.style.height = sidebar.scrollHeight + 'px';
        });
    });

    // Search functionality
    function searchTable(inputId, tableId) {
        const input = document.getElementById(inputId);
        const filter = input.value.toLowerCase();
        const table = document.getElementById(tableId);
        const rows = table.getElementsByTagName('tr');

        for (let i = 1; i < rows.length; i++) {
            const cells = rows[i].getElementsByTagName('td');
            let match = false;
            for (let j = 0; j < cells.length; j++) {
                const cell = cells[j];
                if (cell && cell.textContent.toLowerCase().indexOf(filter) > -1) {
                    match = true;
                    break;
                }
            }
            rows[i].style.display = match ? '' : 'none';
        }
    }

    // Add search event listeners
    const searchTables = [
        'products', 'pending', 'to-ship', 'shipped', 
        'completed', 'cancellation_pending', 'order_canceled'
    ];
    searchTables.forEach(table => {
        document.getElementById(`search-${table}`)?.addEventListener('input', function() {
            searchTable(`search-${table}`, `table-${table}`);
        });
    });

    // Order status update functions
    function updateOrderStatus(orderId, newStatus) {
        fetch(`/seller-page/update_tracking/${orderId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: newStatus })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) location.reload();
            else alert(data.message || 'Failed to update order status');
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while updating the order status');
        });
    }

    function markAsShipped(orderId) {
        fetch(`/mark_shipped/${orderId}`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) location.reload();
        });
    }

    function markAsCompleted(orderId) {
        fetch(`/mark_completed/${orderId}`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) location.reload();
            else alert(data.message || 'Failed to mark order as completed');
        });
    }

    // Event listeners for buttons and actions
    document.querySelectorAll('.pending_delete').forEach(item => {
        item.addEventListener('click', function() {
            const productId = this.closest('tr').querySelector('td:nth-child(2)').textContent.slice(1);
            if (confirm('Are you sure you want to archive this product?')) {
                fetch(`/seller-page/archive_product/${productId}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ archive: 'YES' })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) location.reload();
                    else alert('Failed to archive product');
                })
                .catch(error => console.error('Error:', error));
            }
        });
    });

    document.querySelectorAll('.pending_check').forEach(item => {
        item.addEventListener('click', function() {
            const orderId = this.closest('tr').querySelector('td:nth-child(2)').textContent.slice(1);
            if (confirm('Mark this order as "To Ship"?')) {
                updateOrderStatus(orderId, 'To Ship');
            }
        });
    });

    document.querySelectorAll('.pending_xmark').forEach(item => {
        item.addEventListener('click', function() {
            const pendingId = this.getAttribute('data-id');
            if (confirm("Decline user's order?")) {
                fetch(`/decline_order_request/${pendingId}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) location.reload();
                });
            }
        });
    });

    document.querySelectorAll('.to-ship-button').forEach(item => {
        item.addEventListener('click', function() {
            const orderId = this.closest('tr').querySelector('td:nth-child(2)').textContent.slice(1);
            if (confirm('Mark this order as "Shipped"?')) {
                markAsShipped(orderId);
            }
        });
    });

    document.querySelectorAll('.tracking_dropdown').forEach(dropdown => {
        dropdown.addEventListener('change', function() {
            const newStatus = this.value;
            const orderId = this.closest('tr').querySelector('td:nth-child(2)').textContent.slice(1);
            if (confirm('Change the Order Status?')) {
                updateOrderStatus(orderId, newStatus);
            }
        });
    });

    document.querySelectorAll('.cancel_check').forEach(item => {
        item.addEventListener('click', function() {
            const orderId = this.closest('tr').querySelector('td:nth-child(2)').textContent.slice(1);
            if (confirm('Are you sure you want to approve this cancellation request?')) {
                fetch(`/seller-page/update_cancellation_status/${orderId}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        location.reload();
                    } else {
                        alert(data.message || 'Failed to approve cancellation');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('An error occurred while processing the request');
                });
            }
        });
    });

    document.querySelectorAll('.cancel_xmark').forEach(item => {
        item.addEventListener('click', function() {
            const cancelId = this.getAttribute('data-id');
            if (confirm('Are you sure you want to decline this cancellation request?')) {
                fetch(`/decline_cancel_request/${cancelId}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        location.reload();
                    } else {
                        alert(data.message || 'Failed to decline cancellation');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('An error occurred while processing the request');
                });
            }
        });
    });

    function editProduct(productId) {
        if (!productId) {
            console.error('Product ID is undefined');
            return;
        }
        
        console.log('Fetching product details for ID:', productId); // Debug log
        
        fetch(`/seller-page/get_product/${productId}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                console.log('Received product data:', data); // Debug log
                
                if (data.error) {
                    throw new Error(data.error);
                }
                
                // Populate the edit form
                document.getElementById('edit-product-id').value = data.id;
                document.getElementById('edit-brandname').value = data.brandname || '';
                document.getElementById('edit-name').value = data.name || '';
                document.getElementById('edit-category').value = data.category || '';
                document.getElementById('edit-current-price').value = data.current_price || '';
                document.getElementById('edit-previous-price').value = data.previous_price || '';
                document.getElementById('edit-in-stock').value = data.in_stock || '';
                document.getElementById('edit-description').value = data.description || '';
                
                // Handle flash sale checkbox if it exists
                const flashSaleCheckbox = document.getElementById('edit-flash-sale');
                if (flashSaleCheckbox) {
                    flashSaleCheckbox.checked = data.flash_sale;
                }
                
                // Show the edit modal
                $('#editProductModal').modal('show');
            })
            .catch(error => {
                console.error('Error fetching product details:', error);
                alert('Failed to load product details: ' + error.message);
            });
    }

    // Handle cancellation actions
    document.querySelectorAll('.approve-cancel').forEach(button => {
        button.addEventListener('click', function() {
            const cancelId = this.getAttribute('data-id');
            if (confirm('Are you sure you want to approve this cancellation request?')) {
                fetch(`/seller-page/update_cancellation_status/${cancelId}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        location.reload();
                    } else {
                        alert(data.message || 'Failed to approve cancellation');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('An error occurred while processing the request');
                });
            }
        });
    });

    document.querySelectorAll('.decline-cancel').forEach(button => {
        button.addEventListener('click', function() {
            const cancelId = this.getAttribute('data-id');
            if (confirm('Are you sure you want to decline this cancellation request?')) {
                fetch(`/decline_cancel_request/${cancelId}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        location.reload();
                    } else {
                        alert(data.message || 'Failed to decline cancellation');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('An error occurred while processing the request');
                });
            }
        });
    });
});