using Godot;

public partial class NoteItem : Interactable
{
	[Export] public string NoteTitle { get; set; } = "Archive Note #1";

	[Export(PropertyHint.MultilineText)]
	public string NoteContent { get; set; } = "The doors were locked from the outside.\nCheck drawer #3 at the reception desk..";

	[Export] public string NoteAuthor { get; set; } = "- Head Archivist";

	[Export] public bool RemoveFromWorldOnRead { get; set; } = false;

	public override string GetPrompt(Player player)
	{
		return "E to interact";
	}

	public override void Interact(Player player)
	{
		GameManager.Instance?.SaveAndOpenNote(NoteTitle, NoteContent, NoteAuthor);

		if (RemoveFromWorldOnRead)
			QueueFree();
	}
}
