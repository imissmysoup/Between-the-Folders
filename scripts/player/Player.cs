using Godot;

public partial class Player : CharacterBody3D
{
	[ExportGroup("Movement Speeds (GDD Modul 2)")]
	[Export] public float WalkSpeed { get; set; } = 2.0f;   // Ctrl + WASD
	[Export] public float JogSpeed { get; set; } = 3.0f;    // WASD (Default)
	[Export] public float SprintSpeed { get; set; } = 5.0f; // Shift + WASD (Aula Utama)
	[Export] public float CrouchSpeed { get; set; } = 1.0f; // C (Toggle)

	[ExportGroup("Camera & Crouch")]
	[Export] public float MouseSensitivity { get; set; } = 0.0025f;
	[Export] public float StandingEyeHeight { get; set; } = 1.6f;
	[Export] public float CrouchingEyeHeight { get; set; } = 0.9f;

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

		Input.MouseMode = Input.MouseModeEnum.Captured;
		GameManager.Instance?.NotifyFlashlight(Flashlight.Visible);
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (Input.MouseMode != Input.MouseModeEnum.Captured)
			return;

		if (@event is InputEventMouseMotion mouseMotion)
		{
			RotateY(-mouseMotion.Relative.X * MouseSensitivity);

			float newPitch = Camera.Rotation.X - mouseMotion.Relative.Y * MouseSensitivity;
			float limit = Mathf.DegToRad(80.0f); // Batas pitch ±80 derajat (GDD Hal. 7)
			Camera.Rotation = new Vector3(Mathf.Clamp(newPitch, -limit, limit), 0f, 0f);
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

	public override void _PhysicsProcess(double delta)
	{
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

		UpdateCrouchHeight(dt);
		UpdateInteractionPrompt();
	}

	private float GetCurrentSpeed()
	{
		if (_isCrouching)
			return CrouchSpeed; // Saat crouch terkunci di 1 m/s, tidak bisa sprint

		if (Input.IsActionPressed("walk_slow"))
			return WalkSpeed;

		if (Input.IsActionPressed("sprint"))
			return SprintSpeed;

		return JogSpeed;
	}

	private void ToggleCrouch()
	{
		if (_isCrouching)
		{
			// Cek apakah ada kolong rak di atas kepala sebelum berdiri
			if (CeilingCheck != null && CeilingCheck.IsColliding())
				return;
			_isCrouching = false;
		}
		else
		{
			_isCrouching = true;
		}
	}

	private void UpdateCrouchHeight(float dt)
	{
		float targetEyeY = _isCrouching ? CrouchingEyeHeight : StandingEyeHeight;
		Head.Position = new Vector3(
			Head.Position.X,
			Mathf.Lerp(Head.Position.Y, targetEyeY, 12f * dt),
			Head.Position.Z
		);

		if (_capsule != null)
		{
			float targetHeight = _isCrouching ? 1.0f : 1.8f;
			_capsule.Height = Mathf.Lerp(_capsule.Height, targetHeight, 12f * dt);
			BodyCollision.Position = new Vector3(0f, _capsule.Height * 0.5f, 0f);
		}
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
