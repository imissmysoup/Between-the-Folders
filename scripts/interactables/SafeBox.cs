using Godot;

public partial class SafeBox : Interactable
{
	[Export] public string CorrectCode { get; set; } = "419";
	[Export] public Node3D DoorPivot { get; set; }    // Opsional: engsel pintu brankas
	[Export] public Node3D RewardInside { get; set; } // Opsional: Kunci ke-4 di dalam brankas

	[ExportGroup("Audio (Update v3.0)")]
	[Export] public AudioStream KeypadBeepSfx { get; set; }
	[Export] public AudioStream CodeErrorSfx { get; set; }
	[Export] public AudioStream CodeCorrectSfx { get; set; } // safe_correct.ogg (beep benar)
	[Export] public AudioStream SafeOpenSfx { get; set; }    // safe_open.ogg (selot/pintu besi terbuka)
	
	private bool _isUnlocked = false;
	private bool _isKeypadOpen = false;
	private string _currentInput = "";
	private uint _rewardSavedLayer = 1;

	private CanvasLayer _keypadLayer;
	private Label _displayLabel;

	public override void _Ready()
	{
		if (RewardInside is CollisionObject3D col)
		{
			_rewardSavedLayer = col.CollisionLayer;
			col.CollisionLayer = 0;
		}

		BuildKeypadUi();
	}

	public override string GetPrompt(Player player)
	{
		if (_isUnlocked || _isKeypadOpen) return "";
		return "E to enter safe code";
	}

	public override void Interact(Player player)
	{
		if (_isUnlocked || _isKeypadOpen) return;
		OpenKeypad();
	}

	public override void _Input(InputEvent @event)
	{
		if (!_isKeypadOpen || @event is not InputEventKey keyEvent || !keyEvent.Pressed || keyEvent.Echo)
			return;

		if (keyEvent.Keycode == Key.Escape)
		{
			CloseKeypad();
			GetViewport().SetInputAsHandled();
		}
		else if (keyEvent.Keycode == Key.Backspace)
		{
			ClearInput();
			GetViewport().SetInputAsHandled();
		}
		else if (keyEvent.Keycode == Key.Enter || keyEvent.Keycode == Key.KpEnter)
		{
			SubmitCode();
			GetViewport().SetInputAsHandled();
		}
		else
		{
			string keyStr = OS.GetKeycodeString(keyEvent.Keycode);
			if (keyStr.Length == 1 && char.IsDigit(keyStr[0]))
			{
				AppendDigit(keyStr);
				GetViewport().SetInputAsHandled();
			}
			else if (keyStr.StartsWith("Kp ") && keyStr.Length == 4 && char.IsDigit(keyStr[3]))
			{
				AppendDigit(keyStr[3].ToString());
				GetViewport().SetInputAsHandled();
			}
		}
	}

	private void OpenKeypad()
	{
		_isKeypadOpen = true;
		_currentInput = "";
		UpdateDisplay(Colors.White);
		_keypadLayer.Visible = true;
		Input.MouseMode = Input.MouseModeEnum.Visible;
		GameManager.Instance?.UpdatePrompt("");
	}

	private void CloseKeypad()
	{
		_isKeypadOpen = false;
		_keypadLayer.Visible = false;
		Input.MouseMode = Input.MouseModeEnum.Captured;
	}

	private void AppendDigit(string digit)
	{
		if (_currentInput.Length >= CorrectCode.Length)
			return;

		_currentInput += digit;
		UpdateDisplay(Colors.White);

		if (KeypadBeepSfx != null)
			GameManager.Instance?.PlayOneShotSfx(KeypadBeepSfx, -8f, 0.98f, 1.04f);
	}

	private void ClearInput()
	{
		_currentInput = "";
		UpdateDisplay(Colors.White);

		if (KeypadBeepSfx != null)
			GameManager.Instance?.PlayOneShotSfx(KeypadBeepSfx, -8f, 0.92f, 0.96f);
	}

	private async void SubmitCode()
	{
		if (_currentInput == CorrectCode)
		{
			_isUnlocked = true;
			_displayLabel.Text = "OPENED";
			_displayLabel.Modulate = Colors.LightGreen;

			// 1. Bunyi beep benar langsung saat kode diterima
			if (CodeCorrectSfx != null)
				GameManager.Instance?.PlayOneShotSfx(CodeCorrectSfx, -4f, 0.99f, 1.01f);

			await ToSignal(GetTree().CreateTimer(0.35f), SceneTreeTimer.SignalName.Timeout);
			CloseKeypad();
			UnlockSafeVisual();
		}
		else
		{
			_displayLabel.Text = "ERROR";
			_displayLabel.Modulate = Colors.IndianRed;
			_currentInput = "";

			if (CodeErrorSfx != null)
				GameManager.Instance?.PlayOneShotSfx(CodeErrorSfx, -4f, 0.98f, 1.02f);

			await ToSignal(GetTree().CreateTimer(0.5f), SceneTreeTimer.SignalName.Timeout);
			if (_isKeypadOpen && !_isUnlocked)
				UpdateDisplay(Colors.White);
		}
	}

	private void UnlockSafeVisual()
	{
		// 2. Bunyi pintu brankas terbuka tepat saat pintu mulai berayun
		if (SafeOpenSfx != null)
			GameManager.Instance?.PlayOneShotSfx(SafeOpenSfx, -2f, 0.98f, 1.02f);

		CollisionLayer = 0;

		if (RewardInside is CollisionObject3D col)
			col.CollisionLayer = _rewardSavedLayer;

		Node3D targetDoor = DoorPivot ?? this;
		Tween tween = CreateTween();
		tween.TweenProperty(targetDoor, "rotation_degrees:y", targetDoor.RotationDegrees.Y + 105f, 0.6f);
	}

	private void UpdateDisplay(Color color)
	{
		if (_displayLabel == null) return;
		_displayLabel.Text = _currentInput.PadRight(CorrectCode.Length, '-');
		_displayLabel.Modulate = color;
	}

	private void BuildKeypadUi()
	{
		_keypadLayer = new CanvasLayer { Layer = 10, Visible = false };
		AddChild(_keypadLayer);

		CenterContainer center = new();
		center.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		_keypadLayer.AddChild(center);

		PanelContainer panel = new();
		StyleBoxFlat style = new() { BgColor = new Color(0.12f, 0.12f, 0.14f, 0.95f) };
		style.SetCornerRadiusAll(8);
		style.SetBorderWidthAll(2);
		style.BorderColor = new Color(0.4f, 0.4f, 0.45f);
		panel.AddThemeStyleboxOverride("panel", style);
		center.AddChild(panel);

		MarginContainer margin = new();
		margin.AddThemeConstantOverride("margin_left", 20);
		margin.AddThemeConstantOverride("margin_right", 20);
		margin.AddThemeConstantOverride("margin_top", 16);
		margin.AddThemeConstantOverride("margin_bottom", 16);
		panel.AddChild(margin);

		VBoxContainer vbox = new();
		vbox.AddThemeConstantOverride("separation", 12);
		margin.AddChild(vbox);

		Label title = new() { Text = "SAFE KEYPAD", HorizontalAlignment = HorizontalAlignment.Center };
		vbox.AddChild(title);

		_displayLabel = new Label
		{
			Text = "---",
			HorizontalAlignment = HorizontalAlignment.Center
		};
		_displayLabel.AddThemeFontSizeOverride("font_size", 26);
		vbox.AddChild(_displayLabel);

		GridContainer grid = new() { Columns = 3 };
		grid.AddThemeConstantOverride("h_separation", 8);
		grid.AddThemeConstantOverride("v_separation", 8);
		vbox.AddChild(grid);

		string[] keys = { "1", "2", "3", "4", "5", "6", "7", "8", "9", "CLR", "0", "OK" };
		foreach (string k in keys)
		{
			Button btn = new() { Text = k, CustomMinimumSize = new Vector2(64, 44) };
			string captured = k;
			btn.Pressed += () =>
			{
				if (captured == "CLR") ClearInput();
				else if (captured == "OK") SubmitCode();
				else AppendDigit(captured);
			};
			grid.AddChild(btn);
		}

		Button closeBtn = new() { Text = "Close (Esc)", CustomMinimumSize = new Vector2(0, 36) };
		closeBtn.Pressed += CloseKeypad;
		vbox.AddChild(closeBtn);
	}
}
