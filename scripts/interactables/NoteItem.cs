using Godot;

public partial class NoteItem : Interactable
{
	[Export] public string NoteTitle { get; set; } = "Catatan Arsip #1";

	[Export(PropertyHint.MultilineText)]
	public string NoteContent { get; set; } = "Pintu-pintu sengaja dikunci dari luar.\nCarilah jalan keluar melalui Pintu Utama di Main Hall.";

	[Export] public string NoteAuthor { get; set; } = "- ???";
	[Export] public bool RevealsLocationOnClose { get; set; } = false;
	[Export] public bool RemoveFromWorldOnRead { get; set; } = true;
	[Export] public bool UnlocksPhotoPuzzle { get; set; } = false;
	[Export] public AudioStream PaperSound { get; set; }

	public override string GetPrompt(Player player)
	{
		return "E to interact";
	}

	public override void Interact(Player player)
	{
		GameManager.Instance?.SaveAndOpenNote(NoteTitle, NoteContent, NoteAuthor, RevealsLocationOnClose);
		GameManager.Instance?.PlayOneShotSfx(PaperSound, -2f);

		if (RemoveFromWorldOnRead)
			QueueFree();
		
		if (UnlocksPhotoPuzzle)
			GameManager.Instance?.UnlockPhotoPuzzle();
		
	}
}
