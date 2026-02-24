function deleteRestaurant(id) {
    if (!confirm("Are you sure you want to delete this restaurant?")) {
        return;
    }

    fetch("/admin/delete-restaurant", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ restaurant_id: id })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === "success") {
            alert("Restaurant deleted");
            location.reload();
        } else {
            alert("Error deleting restaurant");
        }
    });
}

function editRestaurant(id) {
    window.location.href = `/admin/edit-restaurant/${id}`;
}