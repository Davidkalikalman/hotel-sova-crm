<?php

namespace Webkul\Email\InboundEmailProcessor;

use Illuminate\Support\Facades\DB;
use Webklex\IMAP\Facades\Client;
use Webkul\Email\Enums\SupportedFolderEnum;
use Webkul\Email\InboundEmailProcessor\Contracts\InboundEmailProcessor;
use Webkul\Email\Repositories\AttachmentRepository;
use Webkul\Email\Repositories\EmailRepository;

class WebklexImapEmailProcessor implements InboundEmailProcessor
{
    /**
     * The IMAP client instance.
     */
    protected $client;

    /**
     * Create a new repository instance.
     *
     * @return void
     */
    public function __construct(
        protected EmailRepository $emailRepository,
        protected AttachmentRepository $attachmentRepository
    ) {
        $this->client = Client::make($this->getDefaultConfigs());

        $this->client->connect();

        if (! $this->client->isConnected()) {
            throw new \Exception('Failed to connect to the mail server.');
        }
    }

    /**
     * Close the connection.
     */
    public function __destruct()
    {
        $this->client->disconnect();
    }

    /**
     * Process messages from all folders.
     */
    public function processMessagesFromAllFolders()
    {
        try {
            $rootFolders = $this->client->getFolders();

            $this->processMessagesFromLeafFolders($rootFolders);
        } catch (\Exception $e) {
            throw new \Exception($e->getMessage());
        }
    }

    /**
     * Process the inbound email.
     *
     * @param  ?\Webklex\PHPIMAP\Message  $message
     */
    public function processMessage($message = null): void
    {
        $attributes = $message->getAttributes();

        $messageId = $attributes['message_id']->first();

        $email = $this->emailRepository->findOneByField('message_id', $messageId);

        if ($email) {
            return;
        }

        $replyToEmails = $this->getEmailsByAttributeCode($attributes, 'to');

        foreach ($replyToEmails as $to) {
            if ($email = $this->emailRepository->findOneWhere(['message_id' => $to])) {
                break;
            }
        }

        if (! isset($email) && isset($attributes['in_reply_to'])) {
            $inReplyTo = $attributes['in_reply_to']->first();

            $email = $this->emailRepository->findOneWhere(['message_id' => $inReplyTo]);

            if (! $email) {
                $email = $this->emailRepository->findOneWhere([['reference_ids', 'like',  '%'.$inReplyTo.'%']]);
            }
        }

        $references = [$messageId];

        if (! isset($email) && isset($attributes['references'])) {
            array_push($references, ...$attributes['references']->all());

            foreach ($references as $reference) {
                if ($email = $this->emailRepository->findOneWhere([['reference_ids', 'like', '%'.$reference.'%']])) {
                    break;
                }
            }
        }

        /**
         * Maps the folder name to the supported folder in our application.
         *
         * To Do: Review this.
         */
        $rawFolder  = $message->getFolder()?->name ?? 'INBOX';
        $folderName = match (true) {
            in_array($rawFolder, ['INBOX', 'Inbox'])                      => SupportedFolderEnum::INBOX->value,
            in_array($rawFolder, ['Important', 'IMPORTANT'])              => SupportedFolderEnum::IMPORTANT->value,
            in_array($rawFolder, ['Starred', 'Flagged', 'FLAGGED'])       => SupportedFolderEnum::STARRED->value,
            in_array($rawFolder, ['Drafts', 'DRAFTS', 'Draft'])           => SupportedFolderEnum::DRAFT->value,
            in_array($rawFolder, ['Sent Mail', 'Sent', 'SENT', 'Sent Items', 'Odoslané']) => SupportedFolderEnum::SENT->value,
            in_array($rawFolder, ['Trash', 'TRASH', 'Deleted', 'Deleted Items', 'Kôš']) => SupportedFolderEnum::TRASH->value,
            default                                                        => '',
        };

        $parentEmail = null;

        if ($email) {
            $parentEmail = $this->emailRepository->update([
                'folders'       => array_unique(array_merge($email->folders, [$folderName])),
                'reference_ids' => array_merge($email->reference_ids ?? [], [$references]),
            ], $email->id);
        }

        $fromEmail = $attributes['from']->first()?->mail ?? '';
        $fromName  = $attributes['from']->first()?->personal ?? $fromEmail;
        $subject   = $attributes['subject']?->first() ?? '(no subject)';

        $email = $this->emailRepository->create([
            'from'          => $fromEmail,
            'subject'       => $subject,
            'name'          => $fromName,
            'reply'         => $message->bodies['html'] ?? $message->bodies['text'],
            'is_read'       => (int) $message->flags()->has('seen'),
            'folders'       => [$folderName],
            'reply_to'      => $this->getEmailsByAttributeCode($attributes, 'to'),
            'cc'            => $this->getEmailsByAttributeCode($attributes, 'cc'),
            'bcc'           => $this->getEmailsByAttributeCode($attributes, 'bcc'),
            'source'        => 'email',
            'user_type'     => 'person',
            'unique_id'     => $messageId,
            'message_id'    => $messageId,
            'reference_ids' => $references,
            'created_at'    => $this->convertToDesiredTimezone($message->date->toDate()),
            'parent_id'     => $parentEmail?->id,
        ]);

        // Auto-create a lead for new top-level INBOX emails (not replies, not sent/junk)
        if ($folderName === SupportedFolderEnum::INBOX->value && $parentEmail === null) {
            $this->createLeadFromEmail($email, $fromEmail, $fromName, $subject);
        }

        if ($message->hasAttachments()) {
            $this->attachmentRepository->uploadAttachments($email, [
                'source'      => 'email',
                'attachments' => $message->getAttachments(),
            ]);
        }
    }

    /**
     * Process the messages from all folders.
     *
     * @param  \Webklex\IMAP\Support\FolderCollection  $rootFoldersCollection
     */
    protected function processMessagesFromLeafFolders($rootFoldersCollection = null): void
    {
        $rootFoldersCollection->each(function ($folder) {
            if (in_array($folder->name, ['All Mail'])) {
                return;
            }

            // Always process this folder's own messages (even if it has sub-folders)
            $folder->query()->since(now()->subDays(10))->get()->each(function ($message) {
                $this->processMessage($message);
            });

            // Then recurse into children if any
            if (! $folder->children->isEmpty()) {
                $this->processMessagesFromLeafFolders($folder->children);
            }
        });
    }

    /**
     * Get the emails by the attribute code.
     */
    protected function getEmailsByAttributeCode(array $attributes, string $attributeCode): array
    {
        $emails = [];

        if (isset($attributes[$attributeCode])) {
            $emails = collect($attributes[$attributeCode]->all())->map(fn ($attribute) => $attribute->mail)->toArray();
        }

        return $emails;
    }

    /**
     * Convert the date to the desired timezone.
     *
     * @param  \Carbon\Carbon  $carbonDate
     * @param  ?string  $targetTimezone
     */
    protected function convertToDesiredTimezone($carbonDate, $targetTimezone = null)
    {
        $targetTimezone = $targetTimezone ?: config('app.timezone');

        return $carbonDate->clone()->setTimezone($targetTimezone);
    }

    /**
     * Auto-create a lead (and person if needed) for a new INBOX email.
     */
    protected function createLeadFromEmail($email, string $fromEmail, string $fromName, string $subject): void
    {
        try {
            // Find or create person
            $person = DB::table('persons')->where('name', $fromName)->first();

            if (! $person) {
                $personId = DB::table('persons')->insertGetId([
                    'name'            => $fromName ?: $fromEmail,
                    'emails'          => json_encode([['value' => $fromEmail, 'label' => 'work']]),
                    'contact_numbers' => json_encode([]),
                    'created_at'      => now(),
                    'updated_at'      => now(),
                ]);
            } else {
                $personId = $person->id;
            }

            // Get first pipeline and its first stage
            $pipeline = DB::table('lead_pipelines')->orderBy('id')->first();
            $stage    = DB::table('lead_pipeline_stages')->orderBy('sort_order')->first();
            $adminId  = DB::table('users')->orderBy('id')->value('id') ?? 1;

            // Create lead and fire lead.create.after event (triggers AI workflow)
            $leadId = DB::table('leads')->insertGetId([
                'title'                 => $subject,
                'description'           => null,
                'lead_value'            => 0,
                'status'                => 1,
                'person_id'             => $personId,
                'user_id'               => $adminId,
                'lead_pipeline_id'      => $pipeline?->id ?? 1,
                'lead_pipeline_stage_id'=> $stage?->id ?? 1,
                'lead_source_id'        => 1, // Email
                'lead_type_id'          => 1,
                'created_at'            => now(),
                'updated_at'            => now(),
            ]);

            // Link email to lead
            DB::table('emails')->where('id', $email->id)->update(['lead_id' => $leadId]);

            // Call AI service directly (Krayin's webhook payload substitution doesn't
            // support raw DB columns like `id`, only custom attributes)
            try {
                $httpClient = new \GuzzleHttp\Client(['timeout' => 5, 'http_errors' => false]);
                $httpClient->post('http://ai-service:5000/draft', [
                    'json' => ['lead_id' => $leadId],
                ]);
            } catch (\Exception $aiEx) {
                \Illuminate\Support\Facades\Log::warning('AI service HTTP call failed: ' . $aiEx->getMessage());
            }

        } catch (\Exception $e) {
            // Non-fatal — email is still saved even if lead creation fails
            \Illuminate\Support\Facades\Log::error('Auto lead creation failed: ' . $e->getMessage());
        }
    }

    /**
     * Get the default configurations.
     */
    protected function getDefaultConfigs(): array
    {
        $defaultConfig = config('imap.accounts.default');

        $defaultConfig['host'] = core()->getConfigData('email.imap.account.host') ?: $defaultConfig['host'];

        $defaultConfig['port'] = core()->getConfigData('email.imap.account.port') ?: $defaultConfig['port'];

        $defaultConfig['encryption'] = core()->getConfigData('email.imap.account.encryption') ?: $defaultConfig['encryption'];

        $defaultConfig['validate_cert'] = (bool) core()->getConfigData('email.imap.account.validate_cert');

        $defaultConfig['username'] = core()->getConfigData('email.imap.account.username') ?: $defaultConfig['username'];

        $defaultConfig['password'] = core()->getConfigData('email.imap.account.password') ?: $defaultConfig['password'];

        return $defaultConfig;
    }
}
