// Copyright GraphCode Sdn Bhd. All Rights Reserved.
//
// GraphCode Market 3 (Docs/GC-MARKET3-COMMUNITY-DESIGN.md §1-3, §5): this licence's own market state, signed in from
// Unreal. The licence and PC key the editor already proves on every market download ARE the sign-in (owner, 5 Dec
// 2026: "auto logged in on their unreal, no login from website"): a profile (a handle set once, a display name, a
// short bio), the packs this licence installed, and its likes and dislikes (M3-R2: only on an installed pack).
//
// Each pack's counts and publisher name come from the public search answer: DISPLAY data, never signed and never
// trusted for anything that writes. The service's routes are customer/market-http.mjs's /v1/market/me|profile|vote;
// the bodies are canonical JSON (sorted keys, JSON.stringify's spelling) because the PC's proof covers their SHA-256.

#pragma once

#include "CoreMinimal.h"
#include "Delegates/Delegate.h"

namespace GcMarket::Community
{
	/** A market profile as the service answers it (never an email, never a licence id). */
	struct FProfile
	{
		FString Handle;
		FString DisplayName;
		FString Bio;
		/** community | first_party */
		FString Tier;
		/** active | suspended */
		FString Status;
		FString Joined;
	};

	/** What this licence is to the market: its profile (unset: none yet), installs (id -> version), votes (id -> +1/-1). */
	struct FMe
	{
		TOptional<FProfile> Profile;
		TMap<FString, FString> Installed;
		TMap<FString, int32> Votes;
	};

	/** One pack's public numbers and who published it. */
	struct FCounts
	{
		int64 Installs = 0;
		int64 Likes = 0;
		int64 Dislikes = 0;
		FString PublisherName;
		bool bCommunity = false;
		/** The service sent the numbers (a market before MARKET3 sends none, and zeros would say something false). */
		bool bNumbers = false;
	};

	// ---- Pure rules, public so a spec holds them ----

	/** The bodies, in canonicalJson's key order. False when a text cannot be sent (a lone surrogate). */
	GRAPHCODE_API bool MeBody(const FString& DeviceId, const FString& LicenceId, const FString& RequestId,
		const TOptional<FString>& SessionSecret, FString& Out);
	/** Handle unset = JSON null (a profile that already has its handle). */
	GRAPHCODE_API bool ProfileBody(const FString& DeviceId, const FString& LicenceId, const FString& RequestId,
		const TOptional<FString>& SessionSecret, const TOptional<FString>& Handle, const FString& DisplayName, const FString& Bio,
		FString& Out);
	/** Vote: 1 like, -1 dislike, 0 clears. */
	GRAPHCODE_API bool VoteBody(const FString& DeviceId, const FString& LicenceId, const FString& RequestId,
		const TOptional<FString>& SessionSecret, const FString& PackId, int32 Vote, FString& Out);

	/** The answers, read strictly: anything off-shape is refused rather than half-believed. */
	GRAPHCODE_API bool AcceptMeReply(const FString& Json, FMe& Out);
	GRAPHCODE_API bool AcceptProfileReply(const FString& Json, FProfile& Out);
	/** The echo must be the pack and vote asked for; the pack's new numbers come back. */
	GRAPHCODE_API bool AcceptVoteReply(const FString& Json, const FString& PackId, int32 Vote, FCounts& OutCounts);
	/** One public search page into Into (id -> numbers and publisher); OutTotal and OutCount say whether to ask again. */
	GRAPHCODE_API bool AcceptCountsPage(const FString& Json, TMap<FString, FCounts>& Into, int64& OutTotal, int32& OutCount);

	/**
	 * The service's own shape rules, checked before anything is sent so the person reads why at once: the handle
	 * (^[A-Z][A-Za-z0-9]{2,31}$), the display name (1-60 characters after trimming) and the bio (up to 280, 4 newlines).
	 * The character and name rules stay the service's (it answers invalid_profile or name_reserved). Empty when fine.
	 */
	GRAPHCODE_API FString ProfileProblem(const TOptional<FString>& Handle, const FString& DisplayName, const FString& Bio);
	/** A refusal code in the person's words ("That handle is taken."), or the code itself when it has none. */
	GRAPHCODE_API FString RefusalText(const FString& Code);
	/** "12 installs, 3 likes, 1 dislike": only the numbers that are not zero; empty when all are. */
	GRAPHCODE_API FString ReceptionText(const FCounts& Counts);

	// ---- MARKET3 S2: community uploads and reports (Docs/GC-MARKET3-COMMUNITY-DESIGN.md §4.1) ----
	//
	// An author keeps a pack as a folder: their GraphCode text, notes, JSON, listed textures, an optional thumb.png, and a
	// short pack.json (id, version, kind, title, summary, and any of description, tags, form, main, depends, requires,
	// library, materials, use, textures.files, entries). The editor writes the rest of pack.json (format, files with
	// sizes and SHA-256, thumbnail, textures.size): nobody types a hash. The market checks it again, signs it with its
	// online key, and lists it, or holds it for a person to read (skills, guides, notes, or anything flagged).

	/** One file an upload sends: its path in the pack, size, SHA-256, and the file it is read from (empty: pack.json). */
	struct FUploadFile
	{
		FString Path;
		int64 Size = 0;
		FString Sha256;
		FString Source;
	};

	/** What a folder would send, and why it cannot be sent yet (Problems). Sig names exactly these bytes. */
	struct FUploadPlan
	{
		FString Folder;
		FString PackId;
		FString Version;
		FString Kind;
		FString Title;
		/** The pack.json to send: the author's fields and the editor's (format, files, thumbnail, textures.size). */
		FString Manifest;
		/** pack.json first, then every file by path, thumb.png among them when there is one. */
		TArray<FUploadFile> Files;
		int64 TextBytes = 0;
		int64 PngBytes = 0;
		/** The first 16 hex of SHA-256 over the manifest and every file's path, size and hash: upload_sig. */
		FString Sig;
		TArray<FString> Problems;
		/** Things worth knowing that do not stop it (the fields the editor wrote, a review it will need). */
		TArray<FString> Notes;
	};

	/**
	 * Reads Folder (absolute, or relative to the project) into Out: never writes. Handle, when known, is this licence's
	 * market handle: the pack id's publisher must be it. False only when the folder or its pack.json cannot be read.
	 */
	GRAPHCODE_API bool PlanUpload(const FString& Folder, const FString& Handle, FUploadPlan& Out);

	/** The proven bodies, canonical JSON as the others. */
	GRAPHCODE_API bool UploadStartBody(const FString& DeviceId, const FString& LicenceId, const FString& RequestId,
		const TOptional<FString>& SessionSecret, const FUploadPlan& Plan, FString& Out);
	GRAPHCODE_API bool UploadFinishBody(const FString& DeviceId, const FString& LicenceId, const FString& RequestId,
		const TOptional<FString>& SessionSecret, const FString& UploadId, FString& Out);
	/** Version unset = the pack as a whole (JSON null). Reason: broken | harmful | stolen | inappropriate | spam | other. */
	GRAPHCODE_API bool ReportBody(const FString& DeviceId, const FString& LicenceId, const FString& RequestId,
		const TOptional<FString>& SessionSecret, const FString& PackId, const TOptional<FString>& Version, const FString& Reason,
		const FString& Text, FString& Out);

	/** Where one file goes: a one-time upload URL of the market's own storage, for exactly this pack version's folder. */
	struct FUploadTarget
	{
		FString Path;
		FString Url;
	};

	/** An upload as this editor session knows it. State: sending | checking | done | failed. Status: approved | pending. */
	struct FUploadRow
	{
		FString PackId;
		FString Version;
		FString State;
		FString Status;
		bool bReview = false;
		TArray<FString> Problems;
		TArray<FString> Flags;
		FString UploadId;
		FDateTime At;
	};

	/** A report this session sent. State: sending | open | failed (Error says why). */
	struct FReportRow
	{
		FString PackId;
		FString Version;
		FString Reason;
		FString State;
		FString ReportId;
		FString Error;
		FDateTime At;
	};

	/** start's answer: one target for every planned file, each a URL into this version's own folder; nothing else. */
	GRAPHCODE_API bool AcceptUploadStartReply(const FString& Json, const FUploadPlan& Plan, const FString& StorageOrigin,
		FString& OutUploadId, TArray<FUploadTarget>& OutTargets);
	/** finish's answer: done (State, Status, bReview, Flags) or failed (Problems), for this pack and version only. */
	GRAPHCODE_API bool AcceptUploadFinishReply(const FString& Json, const FUploadPlan& Plan, FUploadRow& InOut);
	GRAPHCODE_API bool AcceptReportReply(const FString& Json, const FString& PackId, FString& OutReportId);
	/** The reasons a report may give. */
	GRAPHCODE_API const TArray<FString>& ReportReasons();

	// ---- The editor's copy, read by the tab and the verb ----

	class GRAPHCODE_API FState
	{
	public:
		static FState& Get();

		/** Null until the first answer. */
		const FMe* Me() const { return MeRead.IsSet() ? &MeRead.GetValue() : nullptr; }
		const FCounts* CountsOf(const FString& Id) const { return Counts.Find(Id); }
		bool HasCounts() const { return !Counts.IsEmpty(); }
		/** The last refusal or failure, in the person's words; empty after a success. */
		const FString& LastError() const { return ErrorText; }
		/** True while a profile save or a vote is on its way (the buttons wait). */
		bool IsBusy() const { return Busy > 0; }
		FDateTime MeReadAt() const { return MeAt; }
		FDateTime CountsReadAt() const { return CountsAt; }

		/** Ask the service who this licence is to the market. Done (may be null) on the game thread. */
		void RefreshMe(TFunction<void(bool bOk, const FString& Why)> Done);
		/** Every listed pack's numbers from the public search. */
		void RefreshCounts(TFunction<void(bool bOk, const FString& Why)> Done);
		/** Create the profile (Handle set, once) or change its name and bio (Handle unset or the same). */
		void SaveProfile(const TOptional<FString>& Handle, const FString& DisplayName, const FString& Bio,
			TFunction<void(bool bOk, const FString& Why)> Done);
		/**
		 * Like (1), dislike (-1) or clear (0) a pack this project has installed. A pack installed before the market
		 * counted installs (or from another PC's copy) is first fetched once, one small file of the installed version,
		 * so the service knows this licence has it (M3-R2); the bytes are only compared with the signed hash.
		 */
		void Vote(const FString& PackId, int32 Value, TFunction<void(bool bOk, const FString& Why)> Done);

		/**
		 * MARKET3 S2: send a planned upload (Plan.Problems empty): start, each file to its one-time URL, then finish, asked
		 * again while the market checks it. The folder is read again as it is sent; a file that changed since the plan
		 * stops it. Uploads() shows how it went; Done once it is done or failed.
		 */
		void Upload(const FUploadPlan& Plan, TFunction<void(bool bOk, const FString& Why)> Done);
		/** Report a pack (or one version of it) to the market's reviewers. */
		void Report(const FString& PackId, const TOptional<FString>& Version, const FString& Reason, const FString& Text,
			TFunction<void(bool bOk, const FString& Why)> Done);
		/** This session's uploads and reports, newest last. */
		const TArray<FUploadRow>& Uploads() const { return UploadRows; }
		const TArray<FReportRow>& Reports() const { return ReportRows; }
		bool IsUploading() const { return bUploading; }

		/** The copy changed (an answer arrived, a save or vote ended). */
		FSimpleMulticastDelegate& OnChanged() { return Changed; }

		/** A spec's answers: set the copy without the network. */
		void SetForSpecs(const TOptional<FMe>& InMe, const TMap<FString, FCounts>& InCounts);

	private:
		void Finish(bool bOk, const FString& Why, const TFunction<void(bool, const FString&)>& Done);

		TOptional<FMe> MeRead;
		TMap<FString, FCounts> Counts;
		FString ErrorText;
		int32 Busy = 0;
		bool bReadingMe = false;
		bool bReadingCounts = false;
		FDateTime MeAt;
		FDateTime CountsAt;
		FSimpleMulticastDelegate Changed;
		/** Saves and votes that landed: a read begun before one is older than the copy and is not kept. */
		int32 Writes = 0;
		/** This licence's votes of the last minutes: the public numbers are cached (30 s), so these keep the vote's own. */
		TMap<FString, FDateTime> VotedAt;
		TArray<FUploadRow> UploadRows;
		TArray<FReportRow> ReportRows;
		bool bUploading = false;
	};
}
