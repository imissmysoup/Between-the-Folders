using Godot;

public partial class PauseMenu : CanvasLayer
{
	[Export] public Button ResumeButton { get; set; }
	[Export] public Button MainMenuButton { get; set; }
	[Export(PropertyHint.File, "*.tscn")] public string MainMenuScenePath { get; set; } = "";

	public override void _Ready()
	{
		ProcessMode = ProcessModeEnum.Always;
		Visible = false;

		if (ResumeButton != null)
			ResumeButton.Pressed += TogglePause;

		if (MainMenuButton != null)
			MainMenuButton.Pressed += GoToMainMenu;
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (@event.IsActionPressed("pause"))
		{
			TogglePause();
			GetViewport().SetInputAsHandled();
		}
	}

	public void TogglePause()
	{
		bool paused = !GetTree().Paused;
		GetTree().Paused = paused;
		Visible = paused;
		Input.MouseMode = paused ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
	}

	private void GoToMainMenu()
	{
		GetTree().Paused = false;
		Input.MouseMode = Input.MouseModeEnum.Visible;

		if (!string.IsNullOrEmpty(MainMenuScenePath))
			GetTree().ChangeSceneToFile(MainMenuScenePath);
	}
}
