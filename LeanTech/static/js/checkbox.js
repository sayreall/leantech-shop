document.addEventListener('DOMContentLoaded', function() {
    const useSavedAddressCheckbox = document.getElementById('use_saved_address');
    
    // Input and select fields to populate
    const fields = [
        { id: 'first-name', key: 'first_name' },
        { id: 'last-name', key: 'last_name' },
        { id: 'province', key: 'province' },
        { id: 'city', key: 'city' },
        { id: 'postcode', key: 'postcode' },
        { id: 'barangay', key: 'barangay' },
        { id: 'street', key: 'street' },
        { id: 'phone', key: 'phone' },
        { id: 'email', key: 'email' }
    ];
    // Store original values
    const originalValues = {};
    fields.forEach(field => {
        const element = document.getElementById(field.id);
        originalValues[field.id] = element.value;
    });
    if (useSavedAddressCheckbox) {
        useSavedAddressCheckbox.addEventListener('change', async function() {
            const savedAddress = {
                first_name: savedAddressData.first_name,
                last_name: savedAddressData.last_name,
                province: savedAddressData.province,
                city: savedAddressData.city,
                postcode: savedAddressData.postcode,
                barangay: savedAddressData.barangay,
                street: savedAddressData.street,
                phone: savedAddressData.phone,
                email: savedAddressData.email
            };
            
            if (this.checked) {
                // Populate province first
                const provinceSelect = document.getElementById('province');
                const provinceOption = Array.from(provinceSelect.options).find(
                    option => option.value === savedAddress.province
                );
                if (provinceOption) {
                    provinceSelect.value = provinceOption.value;
                    
                    // Trigger change to load cities
                    provinceSelect.dispatchEvent(new Event('change'));
                    // Wait for cities to load
                    await new Promise(resolve => {
                        const checkCities = setInterval(() => {
                            const citySelect = document.getElementById('city');
                            if (citySelect.options.length > 1) {
                                clearInterval(checkCities);
                                
                                // Find and select the saved city
                                const cityOption = Array.from(citySelect.options).find(
                                    option => option.value === savedAddress.city
                                );
                                if (cityOption) {
                                    citySelect.value = cityOption.value;
                                    
                                    // Trigger change to load barangays
                                    citySelect.dispatchEvent(new Event('change'));
                                    // Wait for barangays to load
                                    const checkBarangays = setInterval(() => {
                                        const barangaySelect = document.getElementById('barangay');
                                        if (barangaySelect.options.length > 1) {
                                            clearInterval(checkBarangays);
                                            
                                            // Find and select the saved barangay
                                            const barangayOption = Array.from(barangaySelect.options).find(
                                                option => option.value === savedAddress.barangay
                                            );
                                            if (barangayOption) {
                                                barangaySelect.value = barangayOption.value;
                                            }
                                            resolve();
                                        }
                                    }, 100);
                                }
                            }
                        }, 100);
                    });
                }
                // Populate other fields
                ['first-name', 'last-name', 'postcode', 'street', 'phone', 'email'].forEach(fieldId => {
                    const element = document.getElementById(fieldId);
                    const key = fieldId.replace('-', '_');
                    element.value = savedAddress[key] || '';
                });
            } else {
                // Restore original values
                fields.forEach(field => {
                    const element = document.getElementById(field.id);
                    element.value = originalValues[field.id];
                });
            }
        });
    }
});