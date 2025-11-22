// Modified cities.js
const PSGC_API_BASE_URL = "https://psgc.gitlab.io/api";
// Store location names globally
let locationNames = {
    province: {},
    city: {},
    barangay: {}
};
async function fetchLocations(options) {
    const {
        provinceSelector = '#province', 
        citySelector = '#city', 
        barangaySelector = '#barangay',
        onProvinceChange = fetchCities,
        onCityChange = fetchBarangays
    } = options || {};
    // Fetch Provinces
    async function fetchProvinces() {
        try {
            const response = await fetch(`${PSGC_API_BASE_URL}/provinces/`);
            let provinces = await response.json();
            
            provinces.sort((a, b) => a.name.localeCompare(b.name));
            const provinceSelect = document.querySelector(provinceSelector);
            
            provinces.forEach(province => {
                locationNames.province[province.code] = province.name;
                
                const option = document.createElement('option');
                option.value = province.name;
                option.textContent = province.name;
                option.dataset.code = province.code;
                provinceSelect.appendChild(option);
            });
            // Add change event listener
            provinceSelect.addEventListener('change', onProvinceChange);
        } catch (error) {
            console.error("Error fetching provinces:", error);
        }
    }
    // Fetch Cities
    async function fetchCities() {
        const provinceSelect = document.querySelector(provinceSelector);
        const citySelect = document.querySelector(citySelector);
        const barangaySelect = document.querySelector(barangaySelector);
        
        const selectedOption = provinceSelect.selectedOptions[0];
        const provinceCode = selectedOption ? selectedOption.dataset.code : null;
        
        citySelect.innerHTML = '<option value="">Please select an option.....</option>';
        barangaySelect.innerHTML = '<option value="">Please select an option.....</option>';
        if (!provinceCode) return;
        try {
            const response = await fetch(`${PSGC_API_BASE_URL}/provinces/${provinceCode}/cities-municipalities/`);
            let cities = await response.json();
            
            cities.sort((a, b) => a.name.localeCompare(b.name));
            cities.forEach(city => {
                locationNames.city[city.code] = city.name;
                
                const option = document.createElement('option');
                option.value = city.name;
                option.textContent = city.name;
                option.dataset.code = city.code;
                citySelect.appendChild(option);
            });
            // Add change event listener
            citySelect.addEventListener('change', onCityChange);
        } catch (error) {
            console.error("Error fetching cities:", error);
        }
    }
    // Fetch Barangays
    async function fetchBarangays() {
        const citySelect = document.querySelector(citySelector);
        const barangaySelect = document.querySelector(barangaySelector);
        
        const selectedOption = citySelect.selectedOptions[0];
        const cityCode = selectedOption ? selectedOption.dataset.code : null;
        
        barangaySelect.innerHTML = '<option value="">Please select an option.....</option>';
        if (!cityCode) return;
        try {
            const response = await fetch(`${PSGC_API_BASE_URL}/cities-municipalities/${cityCode}/barangays/`);
            let barangays = await response.json();
            
            barangays.sort((a, b) => a.name.localeCompare(b.name));
            barangays.forEach(barangay => {
                locationNames.barangay[barangay.code] = barangay.name;
                
                const option = document.createElement('option');
                option.value = barangay.name;
                option.textContent = barangay.name;
                option.dataset.code = barangay.code;
                barangaySelect.appendChild(option);
            });
        } catch (error) {
            console.error("Error fetching barangays:", error);
        }
    }
    // Initial fetch of provinces
    await fetchProvinces();
}
// Usage examples:
// For Billing Address
window.addEventListener('DOMContentLoaded', () => {
    if (document.querySelector('#province')) {
        fetchLocations({
            provinceSelector: '#province',
            citySelector: '#city',
            barangaySelector: '#barangay'
        });
    }
});
// For Seller Registration
window.addEventListener('DOMContentLoaded', () => {
    if (document.querySelector('#seller-province')) {
        fetchLocations({
            provinceSelector: '#seller-province',
            citySelector: '#seller-city',
            barangaySelector: '#seller-barangay'
        });
    }
});