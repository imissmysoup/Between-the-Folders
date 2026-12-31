using Godot;

public partial class Player : CharacterBody3D
{
	[ExportGroup("Movement Speeds (GDD Modul 2)")]
	[Export] public float WalkSpeed { get; set; } = 2.0f;
	[Export] public float JogSpeed { get; set; } = 3.0f;
	[Export] public float SprintSpeed { get; set; } = 5.0f;
	[Export] public float CrouchSpeed { get; set; } = 1.0f;

	[ExportGroup("Camera & Crouch")]
	[Export] public float MouseSensitivity { get; set; } = 0.0025f;
	[Export] public float StandingEyeHeight { get; set; } = 1.6f;
	[Export] public float CrouchingEyeHeight { get; set; } = 0.9f;

	[ExportGroup("Cinematic Zoom (Right Click)")]
	[Export] public float NormalFov { get; set; } = 75.0f;
	[Export] public float ZoomFov { get; set; } = 38.0f;
	[Export] public float ZoomTransitionSpeed { get; set; } = 10.0f;
	[Export] public float ZoomSensitivityMultiplier { get; set; } = 0.45f;
	[Export] public float CinematicLookSmoothness { get; set; } = 6.5f;

	[ExportGroup("Wake Up Animation")]
	[Export] public bool PlayWakeUpAnimation { get; set; } = true; // Bisa di-Off di Debug Mode
	[Export] public float WakeUpStartEyeHeight { get; set; } = 0.55f;
	[Export] public float BlackoutHoldDuration { get; set; } = 1.2f; // Lama layar hitam pekat sebelum mata terbuka
	[Export] public float BlackoutFadeDuration { get; set; } = 2.0f; // Lama layar hitam memudar jadi terang
	[Export] public float WakeUpDuration { get; set; } = 3.5f;       // Lama keseluruhan gerak bangun

	[ExportGroup("Node References")]
	[Export] public Node3D Head { get; set; }
	[Export] public Camera3D Camera { get; set; }
	[Export] public RayCast3D InteractRay { get; set; }
	[Export] public RayCast3D CeilingCheck { get; set; }
	[Export] public SpotLight3D Flashlight { get; set; }
	[Export] public CollisionShape3D BodyCollision { get; set; }
	[Export] public AudioStreamPlayer3D FootstepAudio { get; set; }

	[ExportGroup("Flashlight Hand Animation")]
	[Export] public Node3D HandFlashlightModel { get; set; }
	[Export] public bool StartWithFlashlight { get; set; } = false;
	[Export] public float FlashlightAnimDuration { get; set; } = 0.24f;
	
	[ExportGroup("Audio (Modul 4)")]
	[Export] public RayCast3D FloorCheck { get; set; }
	[Export] public AudioStreamPlayer FlashlightClickAudio { get; set; }
	[Export] public AudioStream StoneFootstep { get; set; }
	[Export] public AudioStream WoodFootstep { get; set; }
	[Export] public AudioStream CarpetFootstep { get; set; }
	
	[ExportGroup("Footstep Intervals (Detik per Langkah)")]
	[Export] public float CrouchStepInterval { get; set; } = 0.78f; // sebelumnya 0.68f
	[Export] public float WalkStepInterval { get; set; } = 0.62f;   // sebelumnya 0.52f
	[Export] public float JogStepInterval { get; set; } = 0.55f;    // sebelumnya 0.40f
	[Export] public float SprintStepInterval { get; set; } = 0.38f; // sebelumnya 0.28f

	private Vector3 _flashlightUpPos;
	private Vector3 _flashlightUpRot;
	private Vector3 _flashlightDownPos;

	private bool _hasFlashlight = false;
	private bool _isFlashlightOn = false;
	private bool _isWakingUp = false;
	private Tween _flashlightTween;

	private float _gravity;
	private bool _isCrouching = false;
	private CapsuleShape3D _capsule;
	private string _lastPrompt = "";
	private float _footstepTimer = 0f;

	private Vector3 _prevBodyPos;
	private Vector3 _currBodyPos;
	private float _currentEyeY;
	private float _targetYaw;
	private float _currentYaw;
	private float _targetPitch;
	private float _currentPitch;
	private bool _isSettlingFromZoom = false;

	public override void _Ready()
	{
		_gravity = (float)ProjectSettings.GetSetting("physics/3d/default_gravity");

		Head ??= GetNode<Node3D>("Head");
		Camera ??= GetNode<Camera3D>("Head/Camera3D");
		InteractRay ??= GetNode<RayCast3D>("Head/Camera3D/InteractRay");
		CeilingCheck ??= GetNode<RayCast3D>("CeilingCheck");
		Flashlight ??= GetNode<SpotLight3D>("Head/Camera3D/Flashlight");
		BodyCollision ??= GetNode<CollisionShape3D>("CollisionShape3D");
		FootstepAudio ??= GetNodeOrNull<AudioStreamPlayer3D>("FootstepAudio");
		HandFlashlightModel ??= GetNodeOrNull<Node3D>("Head/Camera3D/HandFlashlight");
		FloorCheck ??= GetNodeOrNull<RayCast3D>("FloorCheck");
		FlashlightClickAudio ??= GetNodeOrNull<AudioStreamPlayer>("FlashlightClickAudio");

		_capsule = BodyCollision.Shape as CapsuleShape3D;

		_prevBodyPos = GlobalPosition;
		_currBodyPos = GlobalPosition;
		_currentEyeY = StandingEyeHeight;

		_targetYaw = _currentYaw = Rotation.Y;
		_targetPitch = _currentPitch = Camera.Rotation.X;
		Camera.Fov = NormalFov;

		Input.MouseMode = Input.MouseModeEnum.Captured;

		_hasFlashlight = StartWithFlashlight;
		_isFlashlightOn = false;
		Flashlight.Visible = false;

		if (HandFlashlightModel != null)
		{
			_flashlightUpPos = HandFlashlightModel.Position;
			_flashlightUpRot = HandFlashlightModel.RotationDegrees;
			_flashlightDownPos = _flashlightUpPos + new Vector3(0f, -0.38f, 0.10f);

			HandFlashlightModel.Position = _flashlightDownPos;
			HandFlashlightModel.RotationDegrees = _flashlightUpRot + new Vector3(-35f, 0f, 0f);
			HandFlashlightModel.Visible = false;
		}

		GameManager.Instance?.SetHasFlashlight(_hasFlashlight);
		GameManager.Instance?.NotifyFlashlight(false);

		if (PlayWakeUpAnimation)
			StartWakeUpAnimation();
		else
			CallDeferred(MethodName.FinishWakeUpImmediate);
	}

	private void FinishWakeUpImmediate()
	{
		GameManager.Instance?.NotifyWakeUpFinished();
	}

	private void StartWakeUpAnimation()
	{
		_isWakingUp = true;
		_currentEyeY = WakeUpStartEyeHeight;

		// Mulai duduk rendah menyender dengan kepala sedikit menunduk & miring
		Head.Position = new Vector3(0f, WakeUpStartEyeHeight, 0f);
		Camera.RotationDegrees = new Vector3(-16f, 0f, -13f);

		// Efek layar hitam kelopak mata terbuka perlahan
		CanvasLayer fadeLayer = new() { Layer = 8 };
		AddChild(fadeLayer);
		ColorRect blackRect = new()
		{
			Color = new Color(0f, 0f, 0f, 1f),
			MouseFilter = Control.MouseFilterEnum.Ignore
		};
		blackRect.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		fadeLayer.AddChild(blackRect);

		float fase1 = WakeUpDuration * 0.42f;
		float fase2 = WakeUpDuration * 0.58f;

		// Tween terpisah khusus blackout (tahan hitam dulu, lalu memudar pelan)
		Tween fadeTween = CreateTween();
		if (BlackoutHoldDuration > 0f)
			fadeTween.TweenInterval(BlackoutHoldDuration);
		fadeTween.TweenProperty(blackRect, "color:a", 0.0f, BlackoutFadeDuration)
			.SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.Out);
		fadeTween.Finished += () => fadeLayer.QueueFree();

		// Tween gerak bangun (mulai setelah blackout hold selesai)
		Tween t = CreateTween();
		if (BlackoutHoldDuration > 0f)
			t.TweenInterval(BlackoutHoldDuration);

		// Fase 1: Membuka mata sambil sedikit mengangkat kepala
		t.Chain().SetParallel(true);
		t.TweenProperty(Camera, "rotation_degrees", new Vector3(-8f, 0f, -5f), fase1)
			.SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
		t.TweenProperty(Head, "position:y", WakeUpStartEyeHeight + 0.16f, fase1)
			.SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);

		// Fase 2: Bangkit berdiri tegak ke tinggi mata normal
		t.Chain().SetParallel(true);
		t.TweenProperty(Head, "position:y", StandingEyeHeight, fase2)
			.SetTrans(Tween.TransitionType.Cubic).SetEase(Tween.EaseType.InOut);
		t.TweenProperty(Camera, "rotation_degrees", Vector3.Zero, fase2)
			.SetTrans(Tween.TransitionType.Cubic).SetEase(Tween.EaseType.Out);

		t.Chain().TweenCallback(Callable.From(() =>
		{
			_currentEyeY = StandingEyeHeight;
			_targetYaw = _currentYaw = Rotation.Y;
			_targetPitch = _currentPitch = Camera.Rotation.X;
			_isWakingUp = false;
			GameManager.Instance?.NotifyWakeUpFinished();
		}));
	}

	private bool IsZoomHeld()
	{
		if (_isWakingUp || Input.MouseMode != Input.MouseModeEnum.Captured)
			return false;

		if (InputMap.HasAction("zoom") && Input.IsActionPressed("zoom"))
			return true;

		return Input.IsMouseButtonPressed(MouseButton.Right);
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (_isWakingUp || Input.MouseMode != Input.MouseModeEnum.Captured)
			return;

		if (@event is InputEventMouseMotion mouseMotion)
		{
			bool zooming = IsZoomHeld();
			float sens = zooming ? MouseSensitivity * ZoomSensitivityMultiplier : MouseSensitivity;

			_targetYaw -= mouseMotion.Relative.X * sens;

			float limit = Mathf.DegToRad(80.0f);
			_targetPitch = Mathf.Clamp(_targetPitch - mouseMotion.Relative.Y * sens, -limit, limit);

			if (!zooming && !_isSettlingFromZoom)
			{
				_currentYaw = _targetYaw;
				_currentPitch = _targetPitch;
				Rotation = new Vector3(0f, _currentYaw, 0f);
				Camera.Rotation = new Vector3(_currentPitch, 0f, 0f);
			}
		}

		if (@event.IsActionPressed("toggle_flashlight"))
		{
			if (_hasFlashlight)
				SetFlashlightState(!_isFlashlightOn);
		}

		if (@event.IsActionPressed("crouch"))
		{
			ToggleCrouch();
		}

		if (@event.IsActionPressed("interact"))
		{
			TryInteract();
		}
	}

	public override void _Process(double delta)
	{
		if (_isWakingUp) return;

		float dt = (float)delta;
		bool zooming = IsZoomHeld();

		float targetFov = zooming ? ZoomFov : NormalFov;
		Camera.Fov = Mathf.Lerp(Camera.Fov, targetFov, 1f - Mathf.Exp(-ZoomTransitionSpeed * dt));

		if (zooming)
		{
			_isSettlingFromZoom = true;
			float lookWeight = 1f - Mathf.Exp(-CinematicLookSmoothness * dt);
			_currentYaw = Mathf.Lerp(_currentYaw, _targetYaw, lookWeight);
			_currentPitch = Mathf.Lerp(_currentPitch, _targetPitch, lookWeight);
			Rotation = new Vector3(0f, _currentYaw, 0f);
			Camera.Rotation = new Vector3(_currentPitch, 0f, 0f);
		}
		else if (_isSettlingFromZoom)
		{
			float releaseWeight = 1f - Mathf.Exp(-25f * dt);
			_currentYaw = Mathf.Lerp(_currentYaw, _targetYaw, releaseWeight);
			_currentPitch = Mathf.Lerp(_currentPitch, _targetPitch, releaseWeight);
			if (Mathf.IsEqualApprox(_currentYaw, _targetYaw, 0.0005f) &&
				Mathf.IsEqualApprox(_currentPitch, _targetPitch, 0.0005f))
			{
				_currentYaw = _targetYaw;
				_currentPitch = _targetPitch;
				_isSettlingFromZoom = false;
			}
			Rotation = new Vector3(0f, _currentYaw, 0f);
			Camera.Rotation = new Vector3(_currentPitch, 0f, 0f);
		}

		float targetEyeY = _isCrouching ? CrouchingEyeHeight : StandingEyeHeight;
		_currentEyeY = Mathf.Lerp(_currentEyeY, targetEyeY, 12f * dt);

		float fraction = (float)Engine.GetPhysicsInterpolationFraction();
		Vector3 smoothPos = _prevBodyPos.Lerp(_currBodyPos, fraction);
		Head.GlobalPosition = new Vector3(smoothPos.X, smoothPos.Y + _currentEyeY, smoothPos.Z);
	}

	public override void _PhysicsProcess(double delta)
	{
		_prevBodyPos = GlobalPosition;

		float dt = (float)delta;
		Vector3 velocity = Velocity;

		if (!IsOnFloor())
			velocity.Y -= _gravity * dt;

		if (_isWakingUp)
		{
			velocity.X = 0f;
			velocity.Z = 0f;
			Velocity = velocity;
			MoveAndSlide();
			_currBodyPos = GlobalPosition;
			return;
		}

		float currentSpeed = GetCurrentSpeed();
		Vector2 inputDir = Input.MouseMode == Input.MouseModeEnum.Captured
			? Input.GetVector("move_left", "move_right", "move_forward", "move_backward")
			: Vector2.Zero;
		Vector3 direction = (Transform.Basis * new Vector3(inputDir.X, 0f, inputDir.Y)).Normalized();

		if (direction != Vector3.Zero)
		{
			velocity.X = direction.X * currentSpeed;
			velocity.Z = direction.Z * currentSpeed;
			HandleFootsteps(dt, currentSpeed);
		}
		else
		{
			velocity.X = Mathf.MoveToward(Velocity.X, 0f, currentSpeed * 10f * dt);
			velocity.Z = Mathf.MoveToward(Velocity.Z, 0f, currentSpeed * 10f * dt);
			_footstepTimer = 0.2f;
		}

		Velocity = velocity;
		MoveAndSlide();
		_currBodyPos = GlobalPosition;

		UpdateCrouchCollider(dt);
		UpdateInteractionPrompt();
	}

	private float GetCurrentSpeed()
	{
		if (_isCrouching) return CrouchSpeed;
		if (IsZoomHeld() || Input.IsActionPressed("walk_slow")) return WalkSpeed;
		if (Input.IsActionPressed("sprint")) return SprintSpeed;
		return JogSpeed;
	}

	private void ToggleCrouch()
	{
		if (_isCrouching)
		{
			if (CeilingCheck != null && CeilingCheck.IsColliding())
				return;
			_isCrouching = false;
		}
		else
		{
			_isCrouching = true;
		}
	}

	private void UpdateCrouchCollider(float dt)
	{
		if (_capsule == null) return;

		float targetHeight = _isCrouching ? 1.0f : 1.8f;
		if (Mathf.IsEqualApprox(_capsule.Height, targetHeight, 0.002f))
		{
			if (_capsule.Height != targetHeight)
			{
				_capsule.Height = targetHeight;
				BodyCollision.Position = new Vector3(0f, targetHeight * 0.5f, 0f);
			}
			return;
		}

		_capsule.Height = Mathf.Lerp(_capsule.Height, targetHeight, 12f * dt);
		BodyCollision.Position = new Vector3(0f, _capsule.Height * 0.5f, 0f);
	}

	private void UpdateInteractionPrompt()
	{
		string prompt = "";
		if (InteractRay != null && InteractRay.IsColliding())
		{
			if (InteractRay.GetCollider() is Interactable interactable)
				prompt = interactable.GetPrompt(this);
		}

		if (prompt != _lastPrompt)
		{
			_lastPrompt = prompt;
			GameManager.Instance?.UpdatePrompt(prompt);
		}
	}

	private void TryInteract()
	{
		if (InteractRay != null && InteractRay.IsColliding())
		{
			if (InteractRay.GetCollider() is Interactable interactable)
			{
				interactable.Interact(this);
				_lastPrompt = null;
				UpdateInteractionPrompt();
			}
		}
	}

	private void HandleFootsteps(float dt, float speed)
	{
		if (!IsOnFloor() || FootstepAudio == null)
			return;

		float interval;
		float volumeDb;

		if (_isCrouching)
		{
			interval = CrouchStepInterval;
			volumeDb = -16f;
		}
		else if (speed <= WalkSpeed + 0.05f)
		{
			interval = WalkStepInterval;
			volumeDb = -12f;
		}
		else if (speed >= SprintSpeed - 0.05f)
		{
			interval = SprintStepInterval;
			volumeDb = -5f;
		}
		else
		{
			interval = JogStepInterval;
			volumeDb = -9f;
		}

		_footstepTimer += dt;
		if (_footstepTimer >= interval)
		{
			_footstepTimer = 0f;
			AudioStream chosen = GetSurfaceFootstep();
			if (chosen == null) return;

			bool isCarpet = chosen == CarpetFootstep;
			FootstepAudio.Bus = isCarpet ? "CarpetFootstep" : "Master";
			FootstepAudio.Stream = chosen;
			FootstepAudio.VolumeDb = isCarpet ? volumeDb - 8f : volumeDb;
			FootstepAudio.PitchScale = isCarpet
				? (float)GD.RandRange(0.68, 0.80)
				: (float)GD.RandRange(0.92, 1.08);
			FootstepAudio.Play();
		}
	}

	private AudioStream GetSurfaceFootstep()
	{
		if (FloorCheck != null && FloorCheck.IsColliding() && FloorCheck.GetCollider() is Node floorNode)
		{
			if (floorNode.IsInGroup("wood") && WoodFootstep != null) return WoodFootstep;
			if (floorNode.IsInGroup("carpet") && CarpetFootstep != null) return CarpetFootstep;
			if (floorNode.IsInGroup("stone") && StoneFootstep != null) return StoneFootstep;
		}
		return StoneFootstep ?? WoodFootstep ?? CarpetFootstep;
	}

	public void AcquireFlashlight(string tutorialMessage)
	{
		_hasFlashlight = true;
		GameManager.Instance?.SetHasFlashlight(true);
		GameManager.Instance?.AddInventoryItem("flashlight", "Flashlight", "An old handheld flashlight found on the floor.");
		SetFlashlightState(true);

		if (!string.IsNullOrEmpty(tutorialMessage))
			ShowFlashlightTutorial(tutorialMessage);
	}

	private void SetFlashlightState(bool turnOn)
	{
		_isFlashlightOn = turnOn;
		Flashlight.Visible = turnOn;
		if (FlashlightClickAudio != null && FlashlightClickAudio.Stream != null)
		{
			FlashlightClickAudio.PitchScale = turnOn ? 1.05f : 0.92f;
			FlashlightClickAudio.Play();
		}
		GameManager.Instance?.NotifyFlashlight(turnOn);

		if (HandFlashlightModel == null) return;

		_flashlightTween?.Kill();
		_flashlightTween = CreateTween().SetParallel(true);
		_flashlightTween.SetTrans(Tween.TransitionType.Cubic).SetEase(Tween.EaseType.Out);

		if (turnOn)
		{
			HandFlashlightModel.Visible = true;
			_flashlightTween.TweenProperty(HandFlashlightModel, "position", _flashlightUpPos, FlashlightAnimDuration);
			_flashlightTween.TweenProperty(HandFlashlightModel, "rotation_degrees", _flashlightUpRot, FlashlightAnimDuration);
		}
		else
		{
			_flashlightTween.TweenProperty(HandFlashlightModel, "position", _flashlightDownPos, FlashlightAnimDuration * 0.9f);
			_flashlightTween.TweenProperty(HandFlashlightModel, "rotation_degrees", _flashlightUpRot + new Vector3(-35f, 0f, 0f), FlashlightAnimDuration * 0.9f);
			_flashlightTween.Finished += () =>
			{
				if (!_isFlashlightOn && HandFlashlightModel != null)
					HandFlashlightModel.Visible = false;
			};
		}
	}

	private void ShowFlashlightTutorial(string text)
	{
		CanvasLayer layer = new() { Layer = 6 };
		AddChild(layer);

		CenterContainer center = new() { MouseFilter = Control.MouseFilterEnum.Ignore };
		center.SetAnchorsPreset(Control.LayoutPreset.FullRect);
		center.OffsetTop = 180; // Ubah posisi vertikal (makin besar makin ke bawah)
		layer.AddChild(center);

		Label lbl = new() { Text = text, HorizontalAlignment = HorizontalAlignment.Center };
		Font uiFont = GD.Load<Font>("res://assets/ui/georgia.ttf");
		if (uiFont != null) lbl.AddThemeFontOverride("font", uiFont);
		lbl.AddThemeFontSizeOverride("font_size", 24); // Ukuran font
		lbl.AddThemeColorOverride("font_color", new Color("#e8e8e8")); // Warna teks
		center.AddChild(lbl);

		Tween t = CreateTween();
		t.TweenInterval(3.2f); // Lama teks tampil (detik)
		t.TweenProperty(lbl, "modulate:a", 0.0f, 1.0f);
		t.Finished += () => layer.QueueFree();
	}
}
