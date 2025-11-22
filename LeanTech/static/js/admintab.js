document.addEventListener("DOMContentLoaded", function () {
    const tabLinks = document.querySelectorAll('.tab-link');
    const tabContents = document.querySelectorAll('.tab-content');

    // Show dashboard content by default
    tabContents.forEach(content => {
        content.style.display = 'none'; // Hide all content
    });
    document.getElementById('dashboard').style.display = 'block'; // Show dashboard content

    tabLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();

            // Hide all tab contents
            tabContents.forEach(content => {
                content.style.display = 'none';
            });

            // Remove active class from all tab links
            tabLinks.forEach(link => {
                link.classList.remove('active');
            });

            // Show the selected tab content
            const tabId = this.getAttribute('data-tab');
            document.getElementById(tabId).style.display = 'block';

            // Add active class to the clicked link
            this.classList.add('active');
        });
    });

    // Set the active class for the dashboard link
    document.querySelector('.tab-link[data-tab="dashboard"]').classList.add('active');

    const ctx = document.getElementById('revenueChart').getContext('2d');
    
    // Fetch weekly sales data
    fetch('/weekly-sales')
        .then(response => response.json())
        .then(data => {
            const revenueChart = new Chart(ctx, {
                type: 'line', // or 'bar', 'pie', etc.
                data: {
                    labels: data.labels,
                    datasets: [{
                        label: 'Weekly Revenue',
                        data: data.revenue,
                        borderColor: '#f97316',
                        backgroundColor: 'rgba(247, 115, 22, 0.2)',
                        borderWidth: 2,
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        })
        .catch(error => console.error('Error fetching weekly sales data:', error));

    let salesChart; // Declare salesChart in a broader scope

    function fetchSalesData() {
        fetch('/sales-by-category')
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                updateSalesChart(data);
            })
    }

    function updateSalesChart(data) {
        const ctx = document.getElementById('salesChart').getContext('2d');
        const categories = data.map(item => item.category);
        const sales = data.map(item => item.total_sales);

        // Check if the salesChart is already initialized
        if (salesChart) {
            // Log the current salesChart object
            console.log('Current salesChart object before update:', salesChart);

            // Update existing chart
            if (salesChart.data && salesChart.data.datasets && salesChart.data.datasets.length > 0) {
                salesChart.data.labels = categories;
                salesChart.data.datasets[0].data = sales;
                salesChart.update();
                console.log('Updated salesChart with new data:', salesChart);
            } else {
                console.error('Chart data structure is not defined.');
            }
        } else {
            // Initialize the chart
            salesChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: categories,
                    datasets: [{
                        label: 'Sales per Category',
                        data: sales,
                        backgroundColor: 'rgba(75, 192, 192, 0.2)',
                        borderColor: 'rgba(75, 192, 192, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });

            // Log the salesChart object after initialization
        }
    }

    // Fetch sales data every 5 seconds
    setInterval(fetchSalesData, 2000);

    // Enhanced filter functionality
    function filterTable() {
        const brandValue = document.getElementById('brand-filter')?.value.toLowerCase() || '';
        const statusValue = document.getElementById('status-filter')?.value.toLowerCase() || '';
        const categoryValue = document.getElementById('categories')?.value.toLowerCase() || '';
        const productStatusValue = document.getElementById('product-status')?.value.toLowerCase() || '';

        const tables = {
            'enhanced-table': { brandCol: 5, statusCol: 7 },  // For transaction table
            'product-table': { categoryCol: 4, statusCol: 7 }  // For products table
        };

        Object.entries(tables).forEach(([tableClass, columns]) => {
            const table = document.querySelector(`.${tableClass}`);
            if (!table) return;

            const rows = table.getElementsByTagName('tr');

            for (let i = 1; i < rows.length; i++) {
                const row = rows[i];
                let showRow = true;

                // Brand filter (for transaction table)
                if (brandValue && columns.brandCol !== undefined) {
                    const brandCell = row.cells[columns.brandCol];
                    if (brandCell && brandValue !== 'all') {
                        showRow = showRow && brandCell.textContent.toLowerCase().includes(brandValue);
                    }
                }

                // Status filter (for both tables)
                if ((statusValue || productStatusValue) && columns.statusCol !== undefined) {
                    const statusCell = row.cells[columns.statusCol];
                    const statusToCheck = tableClass === 'enhanced-table' ? statusValue : productStatusValue;
                    if (statusCell && statusToCheck !== 'all') {
                        showRow = showRow && statusCell.textContent.toLowerCase().includes(statusToCheck);
                    }
                }

                // Category filter (for products table)
                if (categoryValue && columns.categoryCol !== undefined) {
                    const categoryCell = row.cells[columns.categoryCol];
                    if (categoryCell && categoryValue !== 'all') {
                        showRow = showRow && categoryCell.textContent.toLowerCase().includes(categoryValue);
                    }
                }

                row.style.display = showRow ? '' : 'none';
            }
        });
    }

    // Set up filter event listeners
    const filters = ['brand-filter', 'status-filter', 'categories', 'product-status'];
    filters.forEach(filterId => {
        const filter = document.getElementById(filterId);
        if (filter) {
            filter.addEventListener('change', filterTable);
        }
    });

    // Search functionality
    function searchTable(inputId, tableId) {
        const input = document.getElementById(inputId);
        if (!input) return;
        
        const filter = input.value.toLowerCase();
        const table = document.getElementById(tableId) || document.querySelector(`.${tableId}`);
        if (!table) return;
        
        const rows = table.getElementsByTagName('tr');

        for (let i = 1; i < rows.length; i++) {
            const cells = rows[i].getElementsByTagName('td');
            let match = false;

            for (let j = 0; j < cells.length; j++) {
                const cell = cells[j];
                if (cell && cell.textContent.toLowerCase().includes(filter)) {
                    match = true;
                    break;
                }
            }

            if (match && !rows[i].style.display) {
                rows[i].style.display = '';
            } else if (!match) {
                rows[i].style.display = 'none';
            }
        }
    }

    // Set up search event listeners
    const searchInputs = {
        'search-products': 'product-table',
        'search-transactions': 'enhanced-table',
        'user-search': 'user-table',
        'top-selling-search': 'top-selling-table',
        'order-search': 'order-table'
    };

    Object.entries(searchInputs).forEach(([inputId, tableId]) => {
        const input = document.getElementById(inputId);
        if (input) {
            input.addEventListener('input', () => searchTable(inputId, tableId));
        }
    });
});

