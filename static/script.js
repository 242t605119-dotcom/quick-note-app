
const noteInput = document.getElementById("noteInput");
const saveBtn = document.getElementById("saveBtn");
const notesList = document.getElementById("notesList");

let editingNoteId = null;

async function loadNotes() {
    try {
        const response = await fetch("/notes");
        const notes = await response.json();

        notesList.replaceChildren();

        notes.forEach(note => {
            const div = document.createElement("div");
            div.className = "note";

            const content = document.createElement("p");
            content.textContent = note.text;

            const date = document.createElement("small");
            date.textContent = note.created_at;

            const editBtn = document.createElement("button");
            editBtn.textContent = "Edit";
            editBtn.className = "edit-btn";

            editBtn.addEventListener("click", () => {
                noteInput.value = note.text;
                editingNoteId = note.id;
                saveBtn.textContent = "Update Note";
                noteInput.focus();
            });

            const deleteBtn = document.createElement("button");
            deleteBtn.textContent = "Delete";
            deleteBtn.className = "delete-btn";

            deleteBtn.addEventListener("click", async () => {
                if (!confirm("Are you sure you want to delete this note?")) {
                    return;
                }

                const response = await fetch(`/notes/${note.id}`, {
                    method: "DELETE"
                });

                const result = await response.json();

                if (!response.ok) {
                    alert(result.error);
                    return;
                }

                if (editingNoteId === note.id) {
                    cancelEdit();
                }

                await loadNotes();
            });

            div.append(content, date, editBtn, deleteBtn);
            notesList.appendChild(div);
        });

    } catch (error) {
        console.error("Error loading notes:", error);
    }
}

function cancelEdit() {
    editingNoteId = null;
    noteInput.value = "";
    saveBtn.textContent = "Save Note";
}

saveBtn.addEventListener("click", async () => {
    const text = noteInput.value.trim();

    if (!text) {
        alert("Please enter a note!");
        return;
    }

    const isEditing = editingNoteId !== null;

    try {
        const response = await fetch(
            isEditing ? `/notes/${editingNoteId}` : "/notes",
            {
                method: isEditing ? "PUT" : "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text: text })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            alert(result.error);
            return;
        }

        cancelEdit();
        await loadNotes();

    } catch (error) {
        alert("Unable to save note. Please try again.");
        console.error(error);
    }
});

loadNotes();
