using Godot;

public partial class LockedDoor : Interactable
{
	[Export] public string RequiredKeyId { get; set; } = "key_1";
	[Export] public string LockedFeedback { get; set; } = "The door won't budge.";
	[Export] public float OpenAngle { get; set; } = 90.0f;
	[Export] public float SwingDuration { get; set; } = 0.5f;
	[Export(PropertyHint.File, "*.tscn")] public string NextScenePath { get; set; } = "";

	[ExportGroup("Handle & Audio")]
	[Export] public Node3D HandlePivot { get; set; }
	[Export] public AudioStreamPlayer3D LockedAudio { get; set; }
	[Export] public AudioStreamPlayer3D OpenAudio { get; set; }
	[Export] public AudioStreamPlayer3D CloseAudio { get; set; }

	private bool _isUnlocked = false;
	private bool _isOpen = false;
	private bool _isMoving = false;
	private float _closedYaw;

	public override void _Ready()
	{
		_closedYaw = RotationDegrees.Y;
		_isUnlocked = string.IsNullOrEmpty(RequiredKeyId);
		HandlePivot ??= GetNodeOrNull<Node3D>("gagang_pintu");
		LockedAudio ??= GetNodeOrNull<AudioStreamPlayer3D>("LockedAudio");
		OpenAudio ??= GetNodeOrNull<AudioStreamPlayer3D>("OpenAudio");
		CloseAudio ??= GetNodeOrNull<AudioStreamPlayer3D>("CloseAudio");
	}

	public override string GetPrompt(Player player)
	{
		if (_isMoving) return "";
		// Tidak membocorkan status terkunci sebelum dicoba
		return _isOpen ? "E to close door" : "E to open door";
	}

	public override void Interact(Player player)
	{
		if (_isMoving) return;

		if (!_isUnlocked)
		{
			if (!(GameManager.Instance?.HasKey(RequiredKeyId) ?? false))
			{
				PlayLockedRattle();
				return;
			}

			_isUnlocked = true;
		}

		if (!string.IsNullOrEmpty(NextScenePath))
		{
			GetTree().ChangeSceneToFile(NextScenePath);
			return;
		}

		_isMoving = true;
		_isOpen = !_isOpen;

		AudioStreamPlayer3D doorSfx = _isOpen ? OpenAudio : (CloseAudio ?? OpenAudio);
		if (doorSfx != null && doorSfx.Stream != null)
			doorSfx.Play();

		// Animasi gagang ditekan turun lalu kembali saat pintu berayun
		if (HandlePivot != null)
		{
			Tween handleTween = CreateTween();
			handleTween.TweenProperty(HandlePivot, "rotation_degrees:z", -30f, 0.10f);
			handleTween.TweenProperty(HandlePivot, "rotation_degrees:z", 0f, 0.20f);
		}

		float targetYaw = _isOpen ? (_closedYaw + OpenAngle) : _closedYaw;

		Tween tween = CreateTween();
		tween.SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
		tween.TweenProperty(this, "rotation_degrees:y", targetYaw, SwingDuration);
		tween.Finished += () => _isMoving = false;
	}

	private void PlayLockedRattle()
	{
		_isMoving = true;
		GameManager.Instance?.ShowFeedback(LockedFeedback);

		if (LockedAudio != null && LockedAudio.Stream != null)
			LockedAudio.Play();

		if (HandlePivot != null)
		{
			// Gagang dicoba ditekan turun 2x tapi macet
			Tween rattle = CreateTween();
			rattle.TweenProperty(HandlePivot, "rotation_degrees:z", -18f, 0.07f);
			rattle.TweenProperty(HandlePivot, "rotation_degrees:z", -4f, 0.06f);
			rattle.TweenProperty(HandlePivot, "rotation_degrees:z", -22f, 0.08f);
			rattle.TweenProperty(HandlePivot, "rotation_degrees:z", 0f, 0.10f);
			rattle.Finished += () => _isMoving = false;
		}
		else
		{
			GetTree().CreateTimer(0.3f).Timeout += () => _isMoving = false;
		}
	}
}
