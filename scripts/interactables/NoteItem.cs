using Godot;

public partial class NoteItem : Interactable
{
	[Export] public string NoteTitle { get; set; } = "Catatan Arsip #1";

	[Export(PropertyHint.MultilineText)]
	public string NoteContent { get; set; } = "Pintu-pintu sengaja dikunci dari luar.\nPeriksa laci nomor 3 di meja resepsi.";

	[Export] public bool RemoveFromWorldOnRead { get; set; } = false;

	public override string GetPrompt(Player player)
	{
		return $"Press E to read {NoteTitle}";
	}

	public override void Interact(Player player)
	{
		GameManager.Instance?.SaveAndOpenNote(NoteTitle, NoteContent);

		if (RemoveFromWorldOnRead)
			QueueFree();
	}
}
