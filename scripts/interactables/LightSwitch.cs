using Godot;

public partial class LightSwitch : Interactable
{
	[Export] public Node3D TogglePivot { get; set; }
	[Export] public bool IsUp { get; set; } = false;
	[Export] public float FlipAngleDegrees { get; set; } = 22.0f;
	[Export] public AudioStreamPlayer3D ClickAudio { get; set; } // Opsional untuk bunyi klik di Bagian 4B

	public override void _Ready()
	{
		TogglePivot ??= GetNodeOrNull<Node3D>("saklar_tuas");
		ClickAudio ??= GetNodeOrNull<AudioStreamPlayer3D>("ClickAudio");

		if (TogglePivot != null)
		{
			float startAngle = IsUp ? -FlipAngleDegrees : FlipAngleDegrees;
			TogglePivot.RotationDegrees = new Vector3(startAngle, 0f, 0f);
		}
	}

	public override string GetPrompt(Player player)
	{
		return IsUp ? "E to switch down" : "E to switch up";
	}

	public override void Interact(Player player)
	{
		IsUp = !IsUp;

		if (ClickAudio != null && ClickAudio.Stream != null)
			ClickAudio.Play();

		if (TogglePivot != null)
		{
			float targetAngle = IsUp ? -FlipAngleDegrees : FlipAngleDegrees;
			Tween tween = CreateTween();
			tween.SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
			tween.TweenProperty(TogglePivot, "rotation_degrees:x", targetAngle, 0.08f);
		}
	}
}
