using Godot;

public partial class Hud : CanvasLayer
{
	[Export] public Label RoomLabel { get; set; }
	[Export] public Label PromptLabel { get; set; }
	[Export] public CanvasItem FlashlightIcon { get; set; }
	[Export] public Control NotePanel { get; set; }
	[Export] public Label NoteTitle { get; set; }
	[Export] public RichTextLabel NoteBody { get; set; }
	[Export] public Button CloseNoteButton { get; set; }

	public override void _Ready()
	{
		RoomLabel ??= GetNode<Label>("RoomLabel");
		PromptLabel ??= GetNode<Label>("PromptLabel");
		FlashlightIcon ??= GetNode<CanvasItem>("FlashlightIcon");
		NotePanel ??= GetNodeOrNull<Control>("NotePanel");

		PromptLabel.Text = "";
		if (NotePanel != null) NotePanel.Visible = false;
		if (CloseNoteButton != null) CloseNoteButton.Pressed += CloseNote;

		if (GameManager.Instance != null)
		{
			GameManager.Instance.PromptChanged += OnPromptChanged;
			GameManager.Instance.FlashlightToggled += OnFlashlightToggled;
			GameManager.Instance.RoomChanged += OnRoomChanged;
			GameManager.Instance.NoteOpened += OnNoteOpened;
		}
	}

	public override void _ExitTree()
	{
		if (GameManager.Instance != null)
		{
			GameManager.Instance.PromptChanged -= OnPromptChanged;
			GameManager.Instance.FlashlightToggled -= OnFlashlightToggled;
			GameManager.Instance.RoomChanged -= OnRoomChanged;
			GameManager.Instance.NoteOpened -= OnNoteOpened;
		}
	}

	private void OnPromptChanged(string text)
	{
		if (PromptLabel == null) return;
		PromptLabel.Text = text;
		PromptLabel.Visible = !string.IsNullOrEmpty(text);
	}

	private void OnFlashlightToggled(bool isOn)
	{
		if (FlashlightIcon == null) return;
		// Terang saat menyala, redup transparan saat mati (sesuai mockup 1.png & 2.png)
		FlashlightIcon.Modulate = isOn ? new Color(1f, 1f, 1f, 1f) : new Color(1f, 1f, 1f, 0.25f);
	}

	private void OnRoomChanged(string roomName)
	{
		if (RoomLabel != null)
			RoomLabel.Text = roomName;
	}

	private void OnNoteOpened(string title, string content)
	{
		if (NotePanel == null) return;
		if (NoteTitle != null) NoteTitle.Text = title;
		if (NoteBody != null) NoteBody.Text = content;
		NotePanel.Visible = true;
		Input.MouseMode = Input.MouseModeEnum.Visible;
	}

	private void CloseNote()
	{
		if (NotePanel != null) NotePanel.Visible = false;
		Input.MouseMode = Input.MouseModeEnum.Captured;
	}
}
