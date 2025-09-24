document.addEventListener('DOMContentLoaded', function() {
    // Handle sync button clicks
    const syncButtons = document.querySelectorAll('.mux-sync-button');
    syncButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const uploadId = this.dataset.uploadId;
            const url = `/admin/mux-videos/direct-uploads/${uploadId}/sync/`;

            // Disable button and show loading state
            this.disabled = true;
            this.textContent = 'Syncing...';

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
                    'Content-Type': 'application/json',
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Reload the page to show updated status
                    window.location.reload();
                } else {
                    alert('Error syncing upload: ' + data.error);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Error syncing upload');
            })
            .finally(() => {
                this.disabled = false;
                this.textContent = 'Sync with Mux';
            });
        });
    });

    // Handle cancel button clicks
    const cancelButtons = document.querySelectorAll('.mux-cancel-button');
    cancelButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();

            if (!confirm('Are you sure you want to cancel this upload?')) {
                return;
            }

            const uploadId = this.dataset.uploadId;
            const url = `/admin/mux-videos/direct-uploads/${uploadId}/cancel/`;

            // Disable button and show loading state
            this.disabled = true;
            this.textContent = 'Cancelling...';

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
                    'Content-Type': 'application/json',
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Reload the page to show updated status
                    window.location.reload();
                } else {
                    alert('Error cancelling upload: ' + data.error);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Error cancelling upload');
            })
            .finally(() => {
                this.disabled = false;
                this.textContent = 'Cancel Upload';
            });
        });
    });

    // Copy to clipboard functionality
    const copyButtons = document.querySelectorAll('.copy-to-clipboard');
    copyButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const textToCopy = this.dataset.text;

            navigator.clipboard.writeText(textToCopy).then(() => {
                const originalText = this.textContent;
                this.textContent = 'Copied!';
                setTimeout(() => {
                    this.textContent = originalText;
                }, 2000);
            }).catch(err => {
                console.error('Failed to copy text: ', err);
                alert('Failed to copy to clipboard');
            });
        });
    });

    // Auto-refresh for assets in preparing state
    const preparingAssets = document.querySelectorAll('.mux-asset-status.preparing');
    if (preparingAssets.length > 0) {
        // Refresh every 30 seconds if there are assets being prepared
        setTimeout(() => {
            window.location.reload();
        }, 30000);
    }
});