using Godot;

public partial class LevelController : Node3D
{
	[Export] public string RoomName { get; set; } = "Storage Room";
	[Export] public bool AllowSprintInRoom { get; set; } = true;
	[Export] public string OpeningMessage { get; set; } = "";

	public override void _Ready()
	{
		CallDeferred(MethodName.ApplyRoomSettings);

		if (!string.IsNullOrEmpty(OpeningMessage))
			ShowOpeningMessage();
	}

	private void ApplyRoomSettings()
	{
		GameManager.Instance?.SetRoomInfo(RoomName, AllowSprintInRoom);
	}

	private void ShowOpeningMessage()
	{
		CanvasLayer layer = new() { Layer = 5 };
		AddChild(layer);

		CenterContainer center = new() { MouseFilter = Control.MouseFilterEnum.Ignore };
		center.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		center.OffsetBottom = -160;
		layer.AddChild(center);

		Label introLabel = new()
		{
			Text = OpeningMessage,
			HorizontalAlignment = HorizontalAlignment.Center
		};
		introLabel.AddThemeFontSizeOverride("font_size", 22);
		center.AddChild(introLabel);

		Tween tween = CreateTween();
		tween.TweenInterval(3.0f);
		tween.TweenProperty(introLabel, "modulate:a", 0.0f, 1.2f);
		tween.Finished += () => layer.QueueFree();
	}
}
