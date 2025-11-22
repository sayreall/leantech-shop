document.addEventListener('DOMContentLoaded', function() {
    // Get all tabs and contents
    const tabs = document.querySelectorAll('.tab');
    const contents = document.querySelectorAll('.content');

    // Add event listeners for each tab
    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            // Remove active class from all tabs
            tabs.forEach(t => t.classList.remove('active'));
            // Add active class to the clicked tab
            tab.classList.add('active');

            // Hide all contents
            contents.forEach(content => content.classList.remove('active'));

            // Show the content corresponding to the clicked tab
            const target = tab.getAttribute('data-tab');
            document.getElementById(target).classList.add('active');
        });
    });
});