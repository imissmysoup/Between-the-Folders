using Godot;

public partial class LevelController : Node3D
{
	[Export] public string RoomName { get; set; } = "Storage Room";
	[Export] public bool AllowSprintInRoom { get; set; } = true;
	[Export] public string OpeningMessage { get; set; } = "Pintu-pintu terkunci. Cari jalan keluar.";
	[Export] public Font MessageFont { get; set; } // Opsional: pasang font serif yang sama dengan HUD

	private bool _openingShown = false;

	public override void _Ready()
	{
		CallDeferred(MethodName.ApplyRoomSettings);

		if (GameManager.Instance != null)
			GameManager.Instance.WakeUpFinished += OnWakeUpFinished;
	}

	public override void _ExitTree()
	{
		if (GameManager.Instance != null)
			GameManager.Instance.WakeUpFinished -= OnWakeUpFinished;
	}

	private void ApplyRoomSettings()
	{
		GameManager.Instance?.SetRoomInfo(RoomName, AllowSprintInRoom);
	}

	private void OnWakeUpFinished()
	{
		if (_openingShown || string.IsNullOrEmpty(OpeningMessage))
			return;

		_openingShown = true;
		ShowOpeningMessage();
	}

	private void ShowOpeningMessage()
	{
		CanvasLayer layer = new() { Layer = 5 };
		AddChild(layer);

		CenterContainer center = new() { MouseFilter = Control.MouseFilterEnum.Ignore };
		center.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		center.OffsetBottom = -140;
		layer.AddChild(center);

		Label introLabel = new()
		{
			Text = OpeningMessage,
			HorizontalAlignment = HorizontalAlignment.Center,
			Modulate = new Color(1f, 1f, 1f, 0f)
		};
		introLabel.AddThemeFontSizeOverride("font_size", 24);
		if (MessageFont != null)
			introLabel.AddThemeFontOverride("font", MessageFont);
		center.AddChild(introLabel);

		Tween tween = CreateTween();
		tween.TweenProperty(introLabel, "modulate:a", 1.0f, 0.7f);
		tween.TweenInterval(2.8f);
		tween.TweenProperty(introLabel, "modulate:a", 0.0f, 1.1f);
		tween.Finished += () => layer.QueueFree();
	}
}
