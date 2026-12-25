function showAlert(message, type = "success") {
  const el = document.getElementById("live-alert");
  if (!el) return;
  el.textContent = message;
  el.className = `alert alert-${type}`;
  el.classList.remove("hidden");
  clearTimeout(showAlert._timer);
  showAlert._timer = setTimeout(() => el.classList.add("hidden"), 3000);
}

document.addEventListener("click", async (event) => {
  const button = event.target.closest(".fav-btn");
  if (!button) return;

  const bookId = button.dataset.bookId;
  if (!bookId) return;

  try {
    const response = await fetch(`/api/books/${bookId}/favorite`, {
      method: "POST",
      headers: { "X-Requested-With": "XMLHttpRequest" },
    });

    if (response.status === 401) {
      window.location.href = "/login";
      return;
    }

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();

    button.classList.toggle("is-favorite", Boolean(data.is_favorite));
    button.textContent = data.is_favorite ? "Убрать из избранного" : "В избранное";

    if (!data.is_favorite && button.dataset.removeOnFavoritesPage === "true") {
      const card = button.closest("[data-book-card]");
      if (card) card.remove();

      const grid = document.getElementById("favorites-grid");
      if (grid && grid.querySelectorAll("[data-book-card]").length === 0) {
        const empty = document.createElement("p");
        empty.className = "empty-state";
        empty.innerHTML = 'В вашем избранном пока нет книг. Перейдите в <a href="/">общий каталог</a>, чтобы добавить понравившиеся.';
        grid.replaceWith(empty);
      }
    }

    showAlert(data.message || "Избранное обновлено");
  } catch (err) {
    showAlert("Не удалось обновить избранное", "error");
  }
});
