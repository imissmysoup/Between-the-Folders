using Godot;
using System.Collections.Generic;

public partial class GameManager : Node
{
	public static GameManager Instance { get; private set; }

	[Signal] public delegate void PromptChangedEventHandler(string promptText);
	[Signal] public delegate void FlashlightToggledEventHandler(bool isOn);
	[Signal] public delegate void RoomChangedEventHandler(string roomName);
	[Signal] public delegate void NoteOpenedEventHandler(string title, string content);

	// Sesuai GDD Hal. 7: Lari (Sprint) hanya diizinkan di Aula Utama
	public bool AllowSprint { get; set; } = false;

	private readonly HashSet<string> _collectedKeys = new();
	private readonly Dictionary<string, string> _collectedNotes = new();

	public override void _Ready()
	{
		Instance = this;
	}
	
		public override void _ExitTree()
	{
		if (Instance == this)
			Instance = null;
	}

	public void AddKey(string keyId)
	{
		if (!string.IsNullOrEmpty(keyId))
			_collectedKeys.Add(keyId);
	}

	public bool HasKey(string keyId)
	{
		return !string.IsNullOrEmpty(keyId) && _collectedKeys.Contains(keyId);
	}

	public void SaveAndOpenNote(string title, string content)
	{
		if (!string.IsNullOrEmpty(title))
			_collectedNotes[title] = content;

		EmitSignal(SignalName.NoteOpened, title, content);
	}

	public IReadOnlyDictionary<string, string> GetSavedNotes() => _collectedNotes;

	public void SetRoomInfo(string roomName, bool allowSprint)
	{
		AllowSprint = allowSprint;
		EmitSignal(SignalName.RoomChanged, roomName);
	}

	public void UpdatePrompt(string text)
	{
		EmitSignal(SignalName.PromptChanged, text);
	}

	public void NotifyFlashlight(bool isOn)
	{
		EmitSignal(SignalName.FlashlightToggled, isOn);
	}

	public void ResetProgress()
	{
		_collectedKeys.Clear();
		_collectedNotes.Clear();
		AllowSprint = false;
	}
}
