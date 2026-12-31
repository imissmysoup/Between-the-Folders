using Godot;
using System.Collections.Generic;

public class InventoryItemData
{
	public string Id { get; set; }
	public string Name { get; set; }
	public string Description { get; set; }
}

public class NoteData
{
	public string Title { get; set; }
	public string Content { get; set; }
	public string Author { get; set; }
}

public partial class GameManager : Node
{
	public static GameManager Instance { get; private set; }

	[Signal] public delegate void PromptChangedEventHandler(string promptText);
	[Signal] public delegate void FlashlightToggledEventHandler(bool isOn);
	[Signal] public delegate void FlashlightAvailabilityChangedEventHandler(bool hasFlashlight);
	[Signal] public delegate void RoomChangedEventHandler(string roomName);
	[Signal] public delegate void NoteOpenedEventHandler(string title, string content, string author);
	[Signal] public delegate void WakeUpFinishedEventHandler();
	[Signal] public delegate void InventoryUpdatedEventHandler();
	[Signal] public delegate void FeedbackMessageRequestedEventHandler(string message);

	public bool AllowSprint { get; set; } = true;
	public bool HasFlashlight { get; private set; } = false;
	public bool IsLocationRevealed { get; private set; } = false;
	public bool IsWakeUpDone { get; private set; } = false;
	public bool IsNoteOpen { get; private set; } = false;
	public bool IsPhotoPuzzleUnlocked { get; private set; } = false;
	public void UnlockPhotoPuzzle() { IsPhotoPuzzleUnlocked = true; }
	public string CurrentRoomName { get; private set; } = "Storage Room";

	private bool _pendingLocationReveal = false;
	private readonly HashSet<string> _collectedKeys = new();
	private readonly List<InventoryItemData> _inventoryItems = new();
	private readonly List<NoteData> _savedNotes = new();

	public override void _Ready()
	{
		Instance = this;
	}

	public override void _ExitTree()
	{
		if (Instance == this)
			Instance = null;
	}

	public void AddInventoryItem(string id, string name, string description)
	{
		if (string.IsNullOrEmpty(id)) return;
		if (_inventoryItems.Exists(i => i.Id == id)) return;

		_inventoryItems.Add(new InventoryItemData
		{
			Id = id,
			Name = string.IsNullOrEmpty(name) ? id : name,
			Description = description ?? ""
		});
		EmitSignal(SignalName.InventoryUpdated);
	}

	public void AddKey(string keyId, string keyName = "", string description = "")
	{
		if (string.IsNullOrEmpty(keyId)) return;

		_collectedKeys.Add(keyId);
		AddInventoryItem(
			keyId,
			string.IsNullOrEmpty(keyName) ? keyId : keyName,
			string.IsNullOrEmpty(description) ? "A worn key found inside the archive." : description
		);
	}

	public bool HasKey(string keyId)
	{
		return !string.IsNullOrEmpty(keyId) && _collectedKeys.Contains(keyId);
	}

	public void SaveAndOpenNote(string title, string content, string author = "", bool revealsLocationOnClose = false)
	{
		IsNoteOpen = true;

		if (!string.IsNullOrEmpty(title))
		{
			NoteData existing = _savedNotes.Find(n => n.Title == title);
			if (existing != null)
			{
				existing.Content = content;
				existing.Author = author;
			}
			else
			{
				_savedNotes.Add(new NoteData
				{
					Title = title,
					Content = content,
					Author = author
				});
			}
			EmitSignal(SignalName.InventoryUpdated);
		}

		if (revealsLocationOnClose && !IsLocationRevealed)
			_pendingLocationReveal = true;

		EmitSignal(SignalName.NoteOpened, title, content, author);
	}
	
	public string GetItemName(string itemId)
	{
		InventoryItemData item = _inventoryItems.Find(i => i.Id == itemId);
		return item != null ? item.Name : itemId;
	}

	public void NotifyNoteClosed()
	{
		IsNoteOpen = false;

		if (_pendingLocationReveal && !IsLocationRevealed)
		{
			_pendingLocationReveal = false;
			IsLocationRevealed = true;
			EmitSignal(SignalName.RoomChanged, CurrentRoomName);
		}
	}

	public IReadOnlyList<InventoryItemData> GetInventoryItems() => _inventoryItems;
	public IReadOnlyList<NoteData> GetSavedNotes() => _savedNotes;

	public void SetRoomInfo(string roomName, bool allowSprint)
	{
		AllowSprint = allowSprint;
		CurrentRoomName = roomName;

		if (IsLocationRevealed)
			EmitSignal(SignalName.RoomChanged, roomName);
	}

	public void UpdatePrompt(string text)
	{
		EmitSignal(SignalName.PromptChanged, text);
	}

	public void SetHasFlashlight(bool has)
	{
		HasFlashlight = has;
		EmitSignal(SignalName.FlashlightAvailabilityChanged, has);
	}

	public void NotifyFlashlight(bool isOn)
	{
		EmitSignal(SignalName.FlashlightToggled, isOn);
	}

	public void NotifyWakeUpFinished()
	{
		IsWakeUpDone = true;
		EmitSignal(SignalName.WakeUpFinished);
	}

	public void ResetProgress()
	{
		_collectedKeys.Clear();
		_inventoryItems.Clear();
		_savedNotes.Clear();
		AllowSprint = true;
		HasFlashlight = false;
		IsLocationRevealed = false;
		IsWakeUpDone = false;
		IsNoteOpen = false;
		IsPhotoPuzzleUnlocked = false;
		_pendingLocationReveal = false;
		CurrentRoomName = "Storage Room";
	}

	public void ShowFeedback(string message)
	{
		if (!string.IsNullOrEmpty(message))
			EmitSignal(SignalName.FeedbackMessageRequested, message);
	}
	
	public void PlayOneShotSfx(AudioStream stream, float volumeDb = 0f, float pitchMin = 0.95f, float pitchMax = 1.05f)
	{
		if (stream == null) return;

		AudioStreamPlayer player = new()
		{
			Stream = stream,
			VolumeDb = volumeDb,
			PitchScale = (float)GD.RandRange(pitchMin, pitchMax)
		};
		AddChild(player);
		player.Finished += () => player.QueueFree();
		player.Play();
	}
}
