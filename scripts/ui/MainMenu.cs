using Godot;

public partial class MainMenu : Node3D
{
	[ExportGroup("UI Nodes (Hubungkan dari Scene Tree)")]
	[Export] public Button StartButton { get; set; }
	[Export] public Button AboutButton { get; set; }
	[Export] public Button QuitButton { get; set; }
	[Export] public Control AboutPanel { get; set; }
	[Export] public Button CloseAboutButton { get; set; }
	[Export] public RichTextLabel AboutBody { get; set; }

	[ExportGroup("Scene & Camera")]
	[Export(PropertyHint.File, "*.tscn")]
	public string ArchiveBuildingScenePath { get; set; } = "res://scenes/levels/ArchiveBuilding.tscn";
	[Export] public Camera3D MenuCamera { get; set; }

	[ExportGroup("Audio & Hover")]
	[Export] public AudioStream UiClickSfx { get; set; }
	[Export] public bool EnableHoverScale { get; set; } = true;

	private AudioStreamPlayer _uiSfxPlayer;
	private Vector3 _camBaseRot;
	private float _camTime = 0f;
	private bool _isDraggingAbout = false;

	public override void _Ready()
	{
		GetTree().Paused = false;
		Input.MouseMode = Input.MouseModeEnum.Visible;

		MenuCamera ??= GetNodeOrNull<Camera3D>("Camera3D");
		if (MenuCamera != null)
			_camBaseRot = MenuCamera.RotationDegrees;

		UiClickSfx ??= GD.Load<AudioStream>("res://assets/audio/sfx/ui_click.ogg");
		_uiSfxPlayer = new AudioStreamPlayer { ProcessMode = ProcessModeEnum.Always };
		AddChild(_uiSfxPlayer);

		if (AboutPanel != null)
			AboutPanel.Visible = false;

		WireButton(StartButton, OnStartPressed);
		WireButton(AboutButton, OnAboutPressed);
		WireButton(QuitButton, OnQuitPressed);
		WireButton(CloseAboutButton, OnCloseAboutPressed);
		SetupDragScroll();
	}

	public override void _Process(double delta)
	{
		if (MenuCamera == null) return;
		_camTime += (float)delta;
		MenuCamera.RotationDegrees = _camBaseRot + new Vector3(
			Mathf.Sin(_camTime * 0.55f) * 0.25f,
			Mathf.Sin(_camTime * 0.35f) * 0.45f,
			0f
		);
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (AboutPanel != null && AboutPanel.Visible && @event.IsActionPressed("pause"))
		{
			OnCloseAboutPressed();
			GetViewport().SetInputAsHandled();
		}
	}

	private void SetupDragScroll()
	{
		AboutBody ??= AboutPanel?.GetNodeOrNull<RichTextLabel>("Card/MarginContainer/VBoxContainer/AboutBody");
		if (AboutBody == null) return;

		AboutBody.SelectionEnabled = false;
		AboutBody.MouseDefaultCursorShape = Control.CursorShape.PointingHand;

		AboutBody.GuiInput += (InputEvent @event) =>
		{
			if (@event is InputEventMouseButton mb && mb.ButtonIndex == MouseButton.Left)
			{
				_isDraggingAbout = mb.Pressed;
				AboutBody.MouseDefaultCursorShape = _isDraggingAbout
					? Control.CursorShape.Drag
					: Control.CursorShape.PointingHand;
			}
			else if (@event is InputEventMouseMotion mm && _isDraggingAbout)
			{
				VScrollBar vbar = AboutBody.GetVScrollBar();
				if (vbar != null)
					vbar.Value -= mm.Relative.Y;
			}
		};
	}

	private void WireButton(Button btn, System.Action onPressed)
	{
		if (btn == null) return;
		btn.MouseDefaultCursorShape = Control.CursorShape.PointingHand;
		btn.Pressed += () => onPressed?.Invoke();

		btn.MouseEntered += () =>
		{
			PlayUiSfx(-11f, 1.08f);
			if (!EnableHoverScale) return;
			btn.PivotOffset = new Vector2(0f, btn.Size.Y * 0.5f);
			Tween t = CreateTween();
			t.TweenProperty(btn, "scale", new Vector2(1.06f, 1.06f), 0.10f);
		};

		btn.MouseExited += () =>
		{
			if (!EnableHoverScale) return;
			Tween t = CreateTween();
			t.TweenProperty(btn, "scale", Vector2.One, 0.12f);
		};
	}

	private void PlayUiSfx(float volumeDb, float pitch)
	{
		if (UiClickSfx == null || _uiSfxPlayer == null) return;
		_uiSfxPlayer.Stream = UiClickSfx;
		_uiSfxPlayer.VolumeDb = volumeDb;
		_uiSfxPlayer.PitchScale = pitch;
		_uiSfxPlayer.Play();
	}

	private void OnStartPressed()
	{
		GameManager.Instance?.PlayOneShotSfx(UiClickSfx, -4f, 0.94f, 0.98f);
		GameManager.Instance?.ResetProgress();
		if (!string.IsNullOrEmpty(ArchiveBuildingScenePath))
			GetTree().ChangeSceneToFile(ArchiveBuildingScenePath);
	}

	private void OnAboutPressed()
	{
		PlayUiSfx(-5f, 0.96f);
		if (AboutPanel != null) AboutPanel.Visible = true;
		if (AboutBody != null) AboutBody.GetVScrollBar().Value = 0;
	}

	private void OnCloseAboutPressed()
	{
		_isDraggingAbout = false;
		PlayUiSfx(-6f, 0.92f);
		if (AboutPanel != null) AboutPanel.Visible = false;
	}

	private void OnQuitPressed()
	{
		GetTree().Quit();
	}
}
