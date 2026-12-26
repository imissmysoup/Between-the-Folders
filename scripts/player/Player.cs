using Godot;

public partial class Player : CharacterBody3D
{
	[ExportGroup("Movement Speeds (GDD Modul 2)")]
	[Export] public float WalkSpeed { get; set; } = 2.0f;   // Ctrl + WASD
	[Export] public float JogSpeed { get; set; } = 3.0f;    // WASD (Default)
	[Export] public float SprintSpeed { get; set; } = 5.0f; // Shift + WASD
	[Export] public float CrouchSpeed { get; set; } = 1.0f; // C (Toggle)

	[ExportGroup("Camera & Crouch")]
	[Export] public float MouseSensitivity { get; set; } = 0.0025f;
	[Export] public float StandingEyeHeight { get; set; } = 1.6f;
	[Export] public float CrouchingEyeHeight { get; set; } = 0.9f;

	[ExportGroup("Cinematic Zoom (Right Click)")]
	[Export] public float NormalFov { get; set; } = 75.0f;
	[Export] public float ZoomFov { get; set; } = 38.0f;
	[Export] public float ZoomTransitionSpeed { get; set; } = 10.0f;
	[Export] public float ZoomSensitivityMultiplier { get; set; } = 0.45f;
	[Export] public float CinematicLookSmoothness { get; set; } = 6.5f; // Makin kecil (mis. 4.0) makin berat/melayang sinematik

	[ExportGroup("Node References")]
	[Export] public Node3D Head { get; set; }
	[Export] public Camera3D Camera { get; set; }
	[Export] public RayCast3D InteractRay { get; set; }
	[Export] public RayCast3D CeilingCheck { get; set; }
	[Export] public SpotLight3D Flashlight { get; set; }
	[Export] public CollisionShape3D BodyCollision { get; set; }
	[Export] public AudioStreamPlayer3D FootstepAudio { get; set; }

	private float _gravity;
	private bool _isCrouching = false;
	private CapsuleShape3D _capsule;
	private string _lastPrompt = "";
	private float _footstepTimer = 0f;

	// Variabel interpolasi posisi & rotasi sinematik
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

		_capsule = BodyCollision.Shape as CapsuleShape3D;

		_prevBodyPos = GlobalPosition;
		_currBodyPos = GlobalPosition;
		_currentEyeY = StandingEyeHeight;

		_targetYaw = _currentYaw = Rotation.Y;
		_targetPitch = _currentPitch = Camera.Rotation.X;
		Camera.Fov = NormalFov;

		Input.MouseMode = Input.MouseModeEnum.Captured;
		GameManager.Instance?.NotifyFlashlight(Flashlight.Visible);
	}

	private bool IsZoomHeld()
	{
		if (Input.MouseMode != Input.MouseModeEnum.Captured)
			return false;

		if (InputMap.HasAction("zoom") && Input.IsActionPressed("zoom"))
			return true;

		return Input.IsMouseButtonPressed(MouseButton.Right);
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (Input.MouseMode != Input.MouseModeEnum.Captured)
			return;

		if (@event is InputEventMouseMotion mouseMotion)
		{
			bool zooming = IsZoomHeld();
			float sens = zooming ? MouseSensitivity * ZoomSensitivityMultiplier : MouseSensitivity;

			_targetYaw -= mouseMotion.Relative.X * sens;

			float limit = Mathf.DegToRad(80.0f);
			_targetPitch = Mathf.Clamp(_targetPitch - mouseMotion.Relative.Y * sens, -limit, limit);

			// Saat tidak sedang zoom, kamera langsung 1:1 tanpa delay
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
			Flashlight.Visible = !Flashlight.Visible;
			GameManager.Instance?.NotifyFlashlight(Flashlight.Visible);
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
		float dt = (float)delta;
		bool zooming = IsZoomHeld();

		// 1. Transisi halus FOV Zoom
		float targetFov = zooming ? ZoomFov : NormalFov;
		Camera.Fov = Mathf.Lerp(Camera.Fov, targetFov, 1f - Mathf.Exp(-ZoomTransitionSpeed * dt));

		// 2. Efek rotasi kamera sinematik (inersia halus saat Klik Kanan ditahan)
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

		// 3. Interpolasi posisi mata & tinggi crouch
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
			_footstepTimer = 0f;
		}

		Velocity = velocity;
		MoveAndSlide();
		_currBodyPos = GlobalPosition;

		UpdateCrouchCollider(dt);
		UpdateInteractionPrompt();
	}

	private float GetCurrentSpeed()
	{
		if (_isCrouching)
			return CrouchSpeed;

		// Saat sedang menahan zoom, otomatis berjalan pelan supaya stabil
		if (IsZoomHeld() || Input.IsActionPressed("walk_slow"))
			return WalkSpeed;

		if (Input.IsActionPressed("sprint"))
			return SprintSpeed;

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
			{
				prompt = interactable.GetPrompt(this);
			}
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
		if (!IsOnFloor() || FootstepAudio == null || FootstepAudio.Stream == null)
			return;

		float interval = Mathf.Clamp(1.8f / Mathf.Max(speed, 1.0f), 0.32f, 0.85f);
		_footstepTimer += dt;
		if (_footstepTimer >= interval)
		{
			_footstepTimer = 0f;
			FootstepAudio.PitchScale = (float)GD.RandRange(0.92, 1.08);
			FootstepAudio.Play();
		}
	}
}
