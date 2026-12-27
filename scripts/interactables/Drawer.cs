using Godot;

public partial class Drawer : Interactable
{
	[Export] public string DrawerName { get; set; } = "drawer";
	[Export] public Vector3 LocalSlideOffset { get; set; } = new Vector3(0f, 0f, 0.45f);
	[Export] public float SlideDuration { get; set; } = 0.35f;

	[ExportGroup("Lock & Audio")]
	[Export] public string RequiredKeyId { get; set; } = "";
	[Export] public string LockedFeedback { get; set; } = "The drawer won't budge.";
	[Export] public AudioStreamPlayer3D LockedAudio { get; set; }
	[Export] public AudioStreamPlayer3D SlideAudio { get; set; }

	private bool _isOpen = false;
	private bool _isMoving = false;
	private bool _isUnlocked = false;
	private Vector3 _closedPosition;
	private Vector3 _openPosition;

	public override void _Ready()
	{
		_closedPosition = Position;
		_openPosition = _closedPosition + (Transform.Basis.Orthonormalized() * LocalSlideOffset);
		_isUnlocked = string.IsNullOrEmpty(RequiredKeyId);
		LockedAudio ??= GetNodeOrNull<AudioStreamPlayer3D>("LockedAudio");
		SlideAudio ??= GetNodeOrNull<AudioStreamPlayer3D>("SlideAudio");
	}

	public override string GetPrompt(Player player)
	{
		if (_isMoving) return "";
		// Tidak membocorkan status terkunci sebelum ditarik
		return _isOpen
			? $"E to close {DrawerName}"
			: $"E to open {DrawerName}";
	}

	public override void Interact(Player player)
	{
		if (_isMoving) return;

		if (!_isUnlocked)
		{
			if (GameManager.Instance?.HasKey(RequiredKeyId) ?? false)
			{
				_isUnlocked = true;
			}
			else
			{
				_isMoving = true;
				GameManager.Instance?.ShowFeedback(LockedFeedback);

				if (LockedAudio != null && LockedAudio.Stream != null)
					LockedAudio.Play();

				Vector3 jigglePos = _closedPosition + (Transform.Basis.Orthonormalized() * (LocalSlideOffset.Normalized() * 0.02f));
				Tween rattle = CreateTween();
				rattle.TweenProperty(this, "position", jigglePos, 0.06f);
				rattle.TweenProperty(this, "position", _closedPosition, 0.06f);
				rattle.TweenProperty(this, "position", jigglePos, 0.06f);
				rattle.TweenProperty(this, "position", _closedPosition, 0.07f);
				rattle.Finished += () => _isMoving = false;
				return;
			}
		}

		_isMoving = true;
		_isOpen = !_isOpen;

		if (SlideAudio != null && SlideAudio.Stream != null)
			SlideAudio.Play();

		Vector3 targetPos = _isOpen ? _openPosition : _closedPosition;

		Tween tween = CreateTween();
		tween.SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
		tween.TweenProperty(this, "position", targetPos, SlideDuration);
		tween.Finished += () => _isMoving = false;
	}
}
