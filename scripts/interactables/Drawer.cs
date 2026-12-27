using Godot;

public partial class Drawer : Interactable
{
	[Export] public string DrawerName { get; set; } = "drawer";
	[Export] public Vector3 LocalSlideOffset { get; set; } = new Vector3(0f, 0f, 0.45f);
	[Export] public float SlideDuration { get; set; } = 0.35f;

	[ExportGroup("Lock Settings (Kosongkan jika tidak terkunci)")]
	[Export] public string RequiredKeyId { get; set; } = "";
	[Export] public string LockedMessage { get; set; } = "Locked (Requires Drawer Key)";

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
	}

	public override string GetPrompt(Player player)
	{
		if (_isMoving) return "";

		if (!_isUnlocked)
		{
			bool hasKey = GameManager.Instance?.HasKey(RequiredKeyId) ?? false;
			return hasKey ? $"E to unlock {DrawerName}" : LockedMessage;
		}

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
				// Efek laci bergetar pendek saat ditarik dalam kondisi terkunci
				_isMoving = true;
				Vector3 jigglePos = _closedPosition + (Transform.Basis.Orthonormalized() * (LocalSlideOffset.Normalized() * 0.02f));
				Tween rattle = CreateTween();
				rattle.TweenProperty(this, "position", jigglePos, 0.06f);
				rattle.TweenProperty(this, "position", _closedPosition, 0.06f);
				rattle.Finished += () => _isMoving = false;
				return;
			}
		}

		_isMoving = true;
		_isOpen = !_isOpen;

		Vector3 targetPos = _isOpen ? _openPosition : _closedPosition;

		Tween tween = CreateTween();
		tween.SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
		tween.TweenProperty(this, "position", targetPos, SlideDuration);
		tween.Finished += () => _isMoving = false;
	}
}
