document.addEventListener('DOMContentLoaded', function() {
    const sidebar = document.querySelector('.sidebar');
    const profile = document.querySelector('.profile');
    
    profile.addEventListener('click', function() {
        if (sidebar.classList.contains('collapsed')) {
            // Expanding
            sidebar.classList.remove('collapsed');
            profile.classList.remove('collapsed-mode');
            profile.classList.add('expanded-mode');
            
            setTimeout(() => {
                document.querySelectorAll('.username, .profile h2, .menu li a span').forEach(el => {
                    el.style.display = 'block';
                    setTimeout(() => {
                        el.style.opacity = '1';
                        el.style.width = 'auto';
                    }, 50);
                });
            }, 300);
        } else {
            // Collapsing
            profile.classList.remove('expanded-mode');
            profile.classList.add('collapsed-mode');
            
            document.querySelectorAll('.username, .profile h2, .menu li a span').forEach(el => {
                el.style.opacity = '0';
                el.style.width = '0';
                setTimeout(() => {
                    el.style.display = 'none';
                }, 300);
            });
            sidebar.classList.add('collapsed');
        }
    });
});

        /* JS FUNCTIONS FOR PRODUCT MODAL*/

        // Define populateModal globally
        function populateModal(productData) {
            const modal = document.getElementById('productModal');
            const dynamicSpecs = document.getElementById('dynamicSpecs');
            
            modal.setAttribute('data-product-id', productData.id);
            modal.querySelectorAll('.field-value').forEach(field => {
                const fieldName = field.getAttribute('data-field');
                if (fieldName in productData) {
                    field.textContent = productData[fieldName];
                }
            });
        
            // Clear existing specs
            dynamicSpecs.innerHTML = '';
        
            // Populate dynamic specifications
            if (productData.full_specs) {
                const specs = typeof productData.full_specs === 'string' ? 
                    JSON.parse(productData.full_specs) : productData.full_specs;
                for (const [key, value] of Object.entries(specs)) {
                    const specField = document.createElement('div');
                    specField.className = 'spec-field';
                    specField.innerHTML = `
                        <div class="field-label">${key}</div>
                        <div class="field-value" contenteditable="false">${value}</div>
                    `;
                    dynamicSpecs.appendChild(specField);
                }
            }
        }

        // Define showProductModal globally
        window.showProductModal = function(productId) {
            const modal = document.getElementById('productModal');
            console.log('Fetching product:', productId); // Debug log
            
            fetch(`/seller-page/get_product/${productId}`)
                .then(response => response.json())
                .then(data => {
                    console.log('Received data:', data); // Debug log
                    if (!data.error) {
                        populateModal(data);
                        modal.style.display = 'flex';
                    } else {
                        console.error('Error:', data.error);
                    }
                })
                .catch(error => console.error('Error:', error));
        };

        document.addEventListener('DOMContentLoaded', function() {
            const modal = document.getElementById('productModal');
            const orderPopup = document.getElementById('orderPopup');
            const editBtn = modal.querySelector('.edit-btn');
            const saveBtn = modal.querySelector('.save-btn');
            const closeBtn = modal.querySelector('.close');
            const dynamicSpecs = document.getElementById('dynamicSpecs');
        
            // Function to populate modal with product data
            function populateModal(productData) {
                modal.setAttribute('data-product-id', productData.id);
                modal.querySelectorAll('.field-value').forEach(field => {
                    const fieldName = field.getAttribute('data-field');
                    if (fieldName in productData) {
                        field.textContent = productData[fieldName];
                    }
                });
        
                // Clear existing specs
                dynamicSpecs.innerHTML = '';
        
                // Populate dynamic specifications
                if (productData.full_specs) {
                    const specs = JSON.parse(productData.full_specs);
                    for (const [key, value] of Object.entries(specs)) {
                        addSpecField(key, value);
                    }
                }
            }
        
            // Show product modal when clicking on a view icon
            document.querySelectorAll('.view').forEach(icon => {
                icon.addEventListener('click', function(event) {
                    const productId = event.target.closest('.view').getAttribute('data-product-id');
                    if (productId) {
                        showProductModal(productId);
                    } else {
                        console.error("Product ID not found.");
                    }
                });
            });
        
            // Edit button functionality
            editBtn.addEventListener('click', function() {
                modal.querySelectorAll('.field-value').forEach(field => {
                    field.contentEditable = 'true';
                    field.classList.add('editable');
                });
                dynamicSpecs.querySelectorAll('.field-value').forEach(specField => {
                    specField.contentEditable = 'true';
                    specField.classList.add('editable');
                });
                editBtn.style.display = 'none';
                saveBtn.style.display = 'inline-block';
            });
        
            // Save button functionality
            saveBtn.addEventListener('click', function() {
                const productId = modal.getAttribute('data-product-id');
                const updatedData = {};
                modal.querySelectorAll('.field-value').forEach(field => {
                    const fieldName = field.getAttribute('data-field');
                    if (fieldName) {
                        updatedData[fieldName] = field.textContent;
                    }
                });
        
                // Collect dynamic specifications
                const fullSpecs = {};
                dynamicSpecs.querySelectorAll('.spec-field').forEach(specField => {
                    const key = specField.querySelector('.field-label').textContent;
                    const value = specField.querySelector('.field-value').textContent;
                    fullSpecs[key] = value;
                });
                updatedData.full_specs = JSON.stringify(fullSpecs);
        
                // Send updated data to server
                fetch(`/seller-page/update_product/${productId}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(updatedData)
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        alert('Product updated successfully');
                        modal.style.display = 'none';  // Close the modal after saving
                    } else {
                        alert('Failed to update product');
                    }
                })
                .catch(error => console.error('Error:', error))
                .finally(() => {
                    // Reset the modal fields to non-editable
                    modal.querySelectorAll('.field-value').forEach(field => {
                        field.contentEditable = 'false';
                        field.classList.remove('editable');
                    });
                    dynamicSpecs.querySelectorAll('.field-value').forEach(specField => {
                        specField.contentEditable = 'false';
                        specField.classList.remove('editable');
                    });
                    editBtn.style.display = 'inline-block';
                    saveBtn.style.display = 'none';
                });
            });
        
            // Close modal functionality
            modal.querySelector('.close').addEventListener('click', function() {
                modal.style.display = 'none';
            });
        
            // Close modal when clicking outside of it
            window.addEventListener('click', function(event) {
                if (event.target == modal) {
                    modal.style.display = 'none';
                }
            });
        
            // Show Order Popup
            function showOrderPopup() {
                orderPopup.style.display = 'flex';  // Ensure order popup is set to display correctly
            }
        
            // Hide Order Popup
            function hideOrderPopup() {
                orderPopup.style.display = 'none';
            }
        
            document.querySelector('.close').addEventListener('click', hideOrderPopup);
        
        

});
