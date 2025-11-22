document.addEventListener('DOMContentLoaded', function() {
    // Sales Analytics Chart
    const salesAnalyticsOptions = {
        series: [{
            name: 'Sales',
            data: [3000, 2000, 4000, 3500, 2500, 4500, 5500]
        }],
        chart: {
            height: 300,
            type: 'area',
            toolbar: {
                show: false
            },
            zoom: {
                enabled: false
            }
        },
        dataLabels: {
            enabled: false
        },
        stroke: {
            curve: 'smooth',
            width: 2,
            colors: ['#ff8b26']
        },
        fill: {
            type: 'gradient',
            gradient: {
                shadeIntensity: 1,
                opacityFrom: 0.4,
                opacityTo: 0.1,
                stops: [0, 100]
            },
            colors: ['#ff8b26']
        },
        grid: {
            borderColor: 'rgba(140, 143, 163, 0.1)',
            strokeDashArray: 3,
            xaxis: {
                lines: {
                    show: false
                }
            }
        },
        yaxis: {
            title: {
                text: 'Sales Amount',  // Add a title for clarity
                style: {
                    color: '#8c8fa3'
                }
            },
            labels: {
                style: {
                    colors: '#8c8fa3'
                }
            }
        },
        xaxis: {
            categories: [],
            labels: {
                style: {
                    colors: '#8c8fa3'
                }
            }
        },
        markers: {
            size: 4,
            colors: ['#ff8b26'],
            strokeColors: '#fff',
            strokeWidth: 2,
            hover: {
                size: 7,
            }
        },
        tooltip: {
            theme: 'dark'
        }
    };

    // Initialize the sales analytics chart
    const salesAnalyticsChart = new ApexCharts(document.querySelector("#sales-analytics-chart"), salesAnalyticsOptions);
    salesAnalyticsChart.render();

    // Function to fetch and update sales analytics data based on selected timeframe
    function updateSalesAnalytics(timeframe) {
        fetch(`/api/sales-by-timeframe/${timeframe}`)
            .then(response => response.json())
            .then(data => {
                console.log("Sales Analytics Data:", data);  // Debugging line
                console.log("Revenue Data:", data.revenue);  // Check the revenue data
    
                // Ensure revenue data is valid
                if (!data.revenue || data.revenue.some(value => value === null || value === undefined)) {
                    console.error("Invalid revenue data:", data.revenue);
                    return; // Exit if data is invalid
                }
    
                salesAnalyticsChart.updateOptions({
                    series: [{
                        name: 'Sales',
                        data: data.revenue
                    }],
                    xaxis: {
                        categories: data.labels
                    }
                });
            })
            .catch(error => console.error('Error fetching sales analytics data:', error));
    }

    // Event listener for dropdown change for sales analytics
    document.getElementById('analytics-timeframe-select').addEventListener('change', function() {
        const selectedTimeframe = this.value;
        updateSalesAnalytics(selectedTimeframe);
    });

    // Initial load for all data in sales analytics
    updateSalesAnalytics('all');

    // Category Donut Chart
    const categoryOptions = {
        series: [25, 35, 35, 23, 18],
        chart: {
            type: 'donut',
            height: 200
        },
        colors: ['#22d3ee', '#3b82f6', '#eab308', '#ef4444', '#8b5cf6'],
        labels: ['Laptop', 'Desktop', 'Smart Accessories', 'Lorem Lorem', 'Lorem Lorem'],
        plotOptions: {
            pie: {
                donut: {
                    size: '75%',
                    labels: {
                        show: true,
                        total: {
                            show: true,
                            label: '',
                            formatter: function() {
                                return '$6,8K';
                            }
                        }
                    }
                }
            }
        },
        dataLabels: {
            enabled: false
        },
        legend: {
            show: false
        }
    };

    // Initialize the category chart
    const categoryChart = new ApexCharts(document.querySelector("#category-chart"), categoryOptions);
    categoryChart.render();

    // Function to fetch and update sales by category data based on selected timeframe
    function updateSalesByCategory(timeframe) {
        fetch(`/api/categories-by-timeframe/${timeframe}`)
            .then(response => response.json())
            .then(data => {
                const categoryLabels = data.labels;
                const categoryValues = data.data;

                // Check if data is empty
                if (categoryLabels.length === 0 || categoryValues.length === 0) {
                    console.log("No data available for the selected timeframe.");
                    return; // Exit if there's no data
                }

                // Update the category chart
                categoryChart.updateOptions({
                    series: categoryValues,
                    labels: categoryLabels
                });

                // Update the category list in the HTML
                const categoryList = document.querySelector('.category-list');
                categoryList.innerHTML = ''; // Clear existing items

                categoryLabels.forEach((label, index) => {
                    const categoryItem = document.createElement('div');
                    categoryItem.classList.add('category-item');
                    categoryItem.innerHTML = `
                        <div class="item-header">
                            <span class="dot"></span>
                            <span>${label} (${((categoryValues[index] / categoryValues.reduce((a, b) => a + b, 0)) * 100).toFixed(2)}%)</span>
                        </div>
                        <span class="category-count">${categoryValues[index]} CATEGORY PRODUCTS</span>
                        <span class="category-value">$${(categoryValues[index]).toLocaleString()}</span>
                    `;
                    categoryList.appendChild(categoryItem);
                });
            })
            .catch(error => console.error('Error fetching sales by category data:', error));
    }

    // Event listener for dropdown change for category chart
    document.getElementById('timeframe-select').addEventListener('change', function() {
        const selectedTimeframe = this.value;
        updateSalesByCategory(selectedTimeframe);
    });

    // Initial load for category data
    updateSalesByCategory('all');

    // Update charts every 10 seconds
    setInterval(() => {
        updateSalesAnalytics(document.getElementById('analytics-timeframe-select').value);
        updateSalesByCategory(document.getElementById('timeframe-select').value);
    }, 5000); // 10000 milliseconds = 10 seconds

    // Add these functions to your existing admin_chart.js file

    function manageSeller(sellerId, action) {
        if (!confirm(`Are you sure you want to ${action} this seller?`)) {
            return;
        }

        fetch(`/admin/seller/${sellerId}/${action}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert(data.message);
                location.reload(); // Refresh to show updated status
            } else {
                alert(data.message || 'An error occurred');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while processing your request');
        });
    }

    function viewAddress(address) {
        if (!address) {
            alert('No address information available');
            return;
        }

        const addressString = `
Name: ${address.first_name || ''} ${address.last_name || ''}
Email: ${address.email || ''}
Phone: ${address.phone || ''}
Address: ${address.street || ''}, ${address.barangay || ''}
${address.city || ''}, ${address.province || ''} ${address.postcode || ''}
        `.trim();

        alert(addressString);
    }

    // Add search functionality
    document.getElementById('sellerSearchInput').addEventListener('input', function(e) {
        const searchTerm = e.target.value.toLowerCase();
        const rows = document.querySelectorAll('#seller tbody tr');
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(searchTerm) ? '' : 'none';
        });
    });

    function viewUser(userId) {
        // Fetch user details and show in a modal or alert
        fetch(`/admin/user/${userId}`)
            .then(response => response.json())
            .then(data => {
                const userDetails = `
                    User ID: ${data.id}
                    Username: ${data.username}
                    Email: ${data.email}
                    Date Joined: ${data.date_joined}
                    Status: ${data.banned ? 'Banned' : 'Active'}
                `;
                alert(userDetails); // Or show in a modal
            })
            .catch(error => console.error('Error:', error));
    }

    function viewSeller(sellerId) {
        // Fetch seller details and show in a modal or alert
        fetch(`/admin/seller/${sellerId}`)
            .then(response => response.json())
            .then(data => {
                const sellerDetails = `
                    Seller ID: ${data.id}
                    Username: ${data.username}
                    Shop Name: ${data.shop_name}
                    Email: ${data.email}
                    Status: ${data.approval_status}
                    Registration Date: ${data.registration_date}
                `;
                alert(sellerDetails); // Or show in a modal
            })
            .catch(error => console.error('Error:', error));
    }
});