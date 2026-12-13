# Inventario estático HIGH

Corte anterior a cambios funcionales. Lectura estática de fuentes versionadas. Símbolos públicos iniciales o encabezado, dependencias por raíz y puntos de E/S detectados por nombre. Los imports dinámicos y los alias requieren seguimiento manual. Sin consumidores detectados no implica código muerto. Tests excluidos de este índice.

|Archivo|Función o símbolos|Dependencias directas|Señales de E/S|
|---|---|---|---|
|cli.py|green, red, yellow, cyan, bold, build_status_snapshot, cmd_start, cmd_stop|__future__, argparse, dotenv, editorial_context, getpass, json, meta, os, pathlib, psutil, signal, sources, subprocess, sys, tempfile, time, utils|load_json, post, subprocess|
|editorial_context/__init__.py|||sqlite3|
|editorial_context/archive_backfill.py|BackfillReport, backfill_from_cms_api|__future__, dataclasses, editorial_context, os, pathlib, requests, utils|jsonOk, post, prisma, requests, safe_get|
|editorial_context/archive_index.py|ArchiveArticle, upsert_article, get_by_article_id, get_by_canonical_url, set_story_key, upsert_story, add_story_relation, get_all_without_story_key|__future__, dataclasses, editorial_context, json, pathlib, sqlite3, time, utils|sqlite3|
|editorial_context/bundle.py|ContextSnippet, EditorialContextBundle, story_engine_auto_enabled, build_context_bundle|__future__, dataclasses, editorial_context, os, pathlib, sources, utils||
|editorial_context/context_depth.py|ContextDepth, decide_depth|__future__, enum||
|editorial_context/context_store.py|ContextFact, compute_expires_at, store_fact, get_facts, get_facts_for_entities|__future__, dataclasses, datetime, editorial_context, hashlib, pathlib, time||
|editorial_context/db.py|db_path, fts5_supported, ensure_schema, connection, rebuild_database, now_iso|__future__, contextlib, pathlib, sqlite3, time, utils|requests, sqlite3|
|editorial_context/enrichment_slots.py|Snippet, EnrichmentSlot, build_enrichment_slots|__future__, dataclasses, re||
|editorial_context/entities.py|ascii_lower, normalize_entity, extract_localities, extract_entities|__future__, re, unicodedata||
|editorial_context/instrumentation.py|record_ai_call, estimate_tokens, summary|__future__, editorial_context, time, utils||
|editorial_context/metrics.py|record_bundle_event, editorial_metrics_summary, source_metrics_summary|__future__, editorial_context, pathlib, time, utils|requests|
|editorial_context/refresh_context.py|run|__future__, dotenv, os, sources, sys, time, utils||
|editorial_context/retrieval.py|RelationScore, significant_terms, score_candidate, rank_candidates|__future__, dataclasses, datetime, editorial_context, re||
|editorial_context/story_engine.py|StoryAssignment, story_key_from_seed, assign_story|__future__, dataclasses, editorial_context, hashlib, utils||
|editorial_context/timeline.py|TimelineItem, build_timeline|__future__, dataclasses, editorial_context||
|init_data.py||dotenv, os, sys, utils|save_json|
|instagram_layout_designer.py|load_articles, build_html, main|base64, json, os, sys, webbrowser|post|
|layout/__init__.py||||
|layout/image_generator.py|section_color, generate_post, generate_instagram, generate_facebook, generate_instagram_with_engine, generate_facebook_with_engine, save_for_article|PIL, io, openIA, os, requests, tempfile, time, utils|requests, safe_get|
|main_deportes.py|main|dotenv, os, scraping, sys, utils||
|main_fenix.py|main|dotenv, os, scraping, sys, utils||
|main_infobae_policiales.py|main|dotenv, os, scraping, sys, utils||
|main_interior.py|main|dotenv, os, scraping, sys, utils||
|main_judiciales.py|main|__future__, dotenv, os, scraping, sys, time, utils||
|main_locales.py|main|dotenv, os, scraping, sys, utils||
|main_mediosrioja.py|main|dotenv, os, scraping, sys, utils||
|main_nuevarioja.py|main|__future__, dotenv, os, scraping, sys, time, utils||
|main_paparazzi.py|main|dotenv, os, scraping, sys, utils||
|main_policiales.py|main|dotenv, os, scraping, sys, utils||
|meta/__init__.py||||
|meta/facebook_token_manager.py|get_page_token, invalidate_cache, verify_token|hashlib, os, requests, time, utils|fetch, load_json, requests, update_json|
|meta/fb_client.py|prewarm_link_preview, force_facebook_rescrape, post_to_facebook_detailed, post_to_facebook, post_paparazzi_video_to_facebook, post_reel_video_to_facebook, set_video_thumbnail, premium_dedup_key|__future__, bs4, json, meta, os, requests, time, urllib, utils, uuid|load_json, post, requests, safe_get, update_json|
|meta/fb_groups_browser.py|chrome_version, user_agent, browser, logged_in|__future__, contextlib, os, pathlib, playwright, re, subprocess|subprocess|
|meta/fb_groups_worker.py|Blocked, worker_running, post_one, main|__future__, dotenv, meta, os, psutil, random, sys, time, utils|post|
|meta/ig_client.py|IGRateLimitError, rate_limit_until, is_rate_limited, post_to_instagram_detailed, post_to_instagram, post_reel_video_to_instagram, premium_dedup_key, premium_carousel_already_posted|PIL, __future__, layout, openIA, os, requests, tempfile, time, urllib, utils, uuid|load_json, post, requests, update_json|
|meta/ig_insights.py|main|__future__, dotenv, meta, os, requests, sys, time, utils|load_json, requests, save_json|
|meta/instagrapi_client.py|NativeStoryError, session_path, NativeStoryClient, unwrap_link, verify|PIL, __future__, contextlib, instagrapi, json, os, pathlib, tempfile, urllib, utils||
|meta/run_comment_replies.py|main|__future__, dotenv, os, sys, time, utils||
|meta/run_fb.py|main|__future__, dotenv, meta, os, sys, time, utils|load_json, post|
|meta/run_fb_groups.py|spawn_worker, main|__future__, dotenv, meta, os, subprocess, sys, time, utils|subprocess|
|meta/run_ig.py|main|__future__, dotenv, math, meta, os, sys, time, utils|load_json|
|meta/run_native_stories.py|prepare, publish_one, reconcile, main|__future__, dotenv, meta, os, re, sys, time, utils|post|
|meta/run_newscast_library.py|main|__future__, dotenv, os, sys, time, utils||
|meta/run_nightly_newscast.py|main|__future__, argparse, dotenv, json, os, sys, time, utils||
|meta/run_paparazzi_videos.py|main|__future__, dotenv, meta, os, sys, time, utils||
|meta/run_social_formats.py|fetch_article_title, main|__future__, dotenv, meta, os, sys, time, utils|load_json, post|
|meta/run_stories.py|main|__future__, dotenv, os, sys, time, utils|post|
|meta/run_wa_join_story.py|publish, main|__future__, dotenv, instagrapi, meta, os, pathlib, sys, time, utils||
|meta/run_web_feed.py|main|__future__, dotenv, os, sys, time, utils||
|meta/run_whatsapp.py|send, main, spawn_worker|__future__, dotenv, json, meta, os, shutil, subprocess, sys, tempfile, time, utils|subprocess|
|meta/run_x_videos.py|main|__future__, dotenv, meta, os, sys, time, utils||
|meta/whatsapp_worker.py|worker_running, run, main|__future__, dotenv, meta, os, psutil, random, sys, time, utils||
|openIA/__init__.py||||
|openIA/caption_generator.py|generate_caption, invented_riojan_reference, select_highlight_phrase, restore_deck_casing, generate_locality_and_deck, locality_deck_lazy_enabled, ensure_locality_and_deck|json, os, re, time, unicodedata, utils|chat_completion|
|openIA/premium_package_generator.py|PremiumGenerationError, normalize_generated_duplicate_context, validate_generated_payload, generate_premium_package_json|__future__, json, os, re, time, utils|chat_completion|
|openIA/reel_generator.py|scrape_url, generate_reel_meta, analyze_url_for_reel|__future__, bs4, json, os, re, requests, urllib, utils|chat_completion, post, requests, safe_get|
|openIA/rewrite_news.py|rewrite_noticia, build_meta_item, build_web_item, append_queue_items, normalize_meta_queue, is_weather_alert_news, run_rewrite_pipeline, main|copy, datetime, dotenv, openIA, os, re, sys, time, unicodedata, utils|chat_completion, load_json, update_json, update_json_files|
|pipeline/__init__.py||||
|pipeline/custom_post.py|fetch_image_from_url, build_custom_noticia, render_preview_image, publish_custom_post|PIL, __future__, layout, meta, openIA, os, pathlib, pipeline, re, urllib, utils, uuid|post|
|pipeline/node_webapp/__init__.py||||
|pipeline/node_webapp/editorial.py|EditorialSection, EditorialResult, normalize, strip_html, clean_text, get_original_paragraphs, category_to_slug, category_to_name|__future__, bs4, dataclasses, difflib, html, json, os, random, re, time, unicodedata, urllib, utils|chat_completion|
|pipeline/node_webapp/editorial_flags.py|detect_breaking, detect_featured, load_flags, save_flags, clear_breaking, clear_featured, register_breaking, register_featured|__future__, datetime, os, requests, utils|load_json, post, requests, save_json|
|pipeline/node_webapp/media.py|MediaResult, slugify, resolve_source_video, resolve_source_image, convert_main_image_to_webp, generate_og_image, verify_public_image_url, verify_public_video_url|PIL, __future__, dataclasses, datetime, hashlib, layout, os, pathlib, pipeline, re, requests, time, unicodedata, urllib, utils|requests, safe_get|
|pipeline/node_webapp/publisher.py|InvalidCredentialError, classify, utc_now_iso, external_id, validate_post_payload, build_post_payload, post_payload_detailed, post_payload|__future__, datetime, editorial_context, hashlib, os, pipeline, requests, time, typing, urllib, utils|load_json, post, requests, update_json|
|pipeline/publish_web.py|main|__future__, dotenv, os, pipeline, sys, utils||
|preview_pipeline.py|cargar_articulos, make_loader, img_to_datauri, build_gallery, main|PIL, argparse, base64, dotenv, glob, io, json, layout, os, requests, sys, webbrowser|requests|
|remotion/eslint.config.mjs||@remotion/eslint-config-flat||
|remotion/remotion.config.ts||@remotion/cli/config, @remotion/tailwind-v4||
|remotion/render_server.mjs|log, writeServerInfo, removeServerInfo, readBody, enqueue, main|@remotion/bundler, @remotion/renderer, @remotion/tailwind-v4, crypto, fs, http, path, url|renderStill, subprocess|
|remotion/scripts/render_compare.mjs||@remotion/bundler, @remotion/renderer, @remotion/tailwind-v4, fs, path, url|renderMedia, renderStill|
|remotion/src/AutomaticInstagramCard.tsx|AUTOMATIC_IG_W, AUTOMATIC_IG_H, AutomaticInstagramCardSchema, resolveVariant, AutomaticInstagramCard|./PremiumSlide, ./shared/StillLayout, ./shared/designSystem, ./shared/editorial/ContextChip, ./shared/editorial/EditorialTexture, ./shared/editorial/HeadlineBlock, ./shared/editorial/HeroMedia, ./shared/fitText, react, zod||
|remotion/src/EditorialReel.tsx|EDITORIAL_OUTRO_FRAMES, REEL_HEADER_H, REEL_MEDIA_TOP, REEL_PANEL_BOTTOM, REEL_SECTION_H, REEL_FOOTER_H, EditorialReel|./Main, ./shared/Grain, ./shared/designSystem, ./shared/fitText, ./shared/fonts, @remotion/media, react, remotion||
|remotion/src/FacebookOgCard.tsx|FB_OG_W, FB_OG_H, FacebookOgCardSchema, FacebookOgCard|./shared/Grain, ./shared/designSystem, ./shared/editorial/EditorialMasthead, ./shared/editorial/HeadlineBlock, ./shared/editorial/SocialFooter, ./shared/fonts, react, remotion, zod||
|remotion/src/Main.tsx|MainSchema, Main|./constants, ./shared/HighlightedTitle, @remotion/media, remotion, zod||
|remotion/src/Outro.tsx|Outro|./constants, @remotion/effects/glow, @remotion/effects/shine, remotion||
|remotion/src/PaparazziClip.tsx|PAPARAZZI_CLIP_W, PAPARAZZI_CLIP_H, PaparazziClipSchema, PaparazziClip|./shared/StillLayout, ./shared/designSystem, @remotion/media, react, remotion, zod||
|remotion/src/PremiumSlide.tsx|PREMIUM_SLIDE_W, PREMIUM_SLIDE_H, PREMIUM_HEADLINE_SCALE, PREMIUM_MASTHEAD_H, PREMIUM_FOOTER_H, PREMIUM_CHROME_SCALE, PremiumSlideSchema, PremiumSlide|./shared/FittedTitle, ./shared/StillLayout, ./shared/designSystem, ./shared/editorial/BrandSignature, ./shared/editorial/ContextChip, ./shared/editorial/DataModule, ./shared/editorial/EditorialTexture, ./shared/editorial/HeadlineBlock, ./shared/editorial/HeroMedia, ./shared/editorial/KeyPointCard, ./shared/editorial/QuoteModule, ./shared/editorial/StoryRail, react, zod||
|remotion/src/Root.tsx|RemotionRoot|./AutomaticInstagramCard, ./EditorialReel, ./FacebookOgCard, ./Main, ./Outro, ./PaparazziClip, ./PremiumSlide, ./constants, ./v2/register, remotion||
|remotion/src/constants.ts|ROJO, BORDO, AZUL, NEGRO, FOOTER_BG, WHITE, GRADIENT_TOP, GRADIENT_HEADLINE_SOLID|||
|remotion/src/index.ts||./Root, remotion||
|remotion/src/shared/FittedTitle.tsx|normalizeWord, flagPhrases, assignWordsToLines, FittedTitle|./fitText, react||
|remotion/src/shared/Grain.tsx|Grain|react||
|remotion/src/shared/HighlightedTitle.tsx|escapeRegExp, splitWithHighlights, HighlightedTitle|react||
|remotion/src/shared/LegacyStillLayout.tsx|LegacyStillLayout|../constants, react, remotion||
|remotion/src/shared/SlideCounter.tsx|SlideCounter|./designSystem, react||
|remotion/src/shared/StillLayout.tsx|MASTHEAD_H, FOOTER_H, StillLayout|./Grain, ./SlideCounter, ./designSystem, ./editorial/EditorialMasthead, ./editorial/EditorialTexture, ./editorial/SocialFooter, ./editorial/SourceCredit, ./editorial/SwipeCue, ./fonts, react, remotion||
|remotion/src/shared/designSystem.ts|FONT_DISPLAY, FONT_TEXT, FONT_SERIF, WEIGHT, CANVAS, SAFE, SECTION_BLUE_DARK, MODES|../constants||
|remotion/src/shared/editorial/BrandSignature.tsx|BrandSignature|../FittedTitle, ../designSystem, ./SocialMark, react, remotion||
|remotion/src/shared/editorial/ContextChip.tsx|ContextChip|../designSystem, react||
|remotion/src/shared/editorial/DataModule.tsx|DataModule|../designSystem, react||
|remotion/src/shared/editorial/EditorialMasthead.tsx|EditorialMasthead|../designSystem, react, remotion||
|remotion/src/shared/editorial/EditorialTexture.tsx|EditorialTexture|../designSystem, react||
|remotion/src/shared/editorial/HeadlineBlock.tsx|HeadlineBlock, EditorialRule|../FittedTitle, ../designSystem, react||
|remotion/src/shared/editorial/HeroMedia.tsx|HeroMedia|../designSystem, react, remotion||
|remotion/src/shared/editorial/KeyPointCard.tsx|splitKeyPoint, KeyPointCard|../FittedTitle, ../designSystem, react||
|remotion/src/shared/editorial/QuoteModule.tsx|QuoteModule|../FittedTitle, ../designSystem, react||
|remotion/src/shared/editorial/SocialFooter.tsx|SocialFooter|../designSystem, ./SocialMark, react||
|remotion/src/shared/editorial/SocialMark.tsx|SocialMark|../designSystem, react, remotion||
|remotion/src/shared/editorial/SourceCredit.tsx|SourceCredit|../designSystem, react||
|remotion/src/shared/editorial/StoryRail.tsx|StoryRail|../designSystem, react||
|remotion/src/shared/editorial/SwipeCue.tsx|SwipeCue|../designSystem, react||
|remotion/src/shared/editorial/index.ts||./BrandSignature, ./ContextChip, ./DataModule, ./EditorialMasthead, ./EditorialTexture, ./HeadlineBlock, ./HeroMedia, ./KeyPointCard, ./QuoteModule, ./SourceCredit, ./StoryRail, ./SwipeCue||
|remotion/src/shared/fitText.ts|measureWidth, breakLongWord, wrapAtSize, fitText|||
|remotion/src/shared/fonts.ts|loadFontsOnce, waitTwoFrames, useFontsReady|react, remotion||
|remotion/src/shared/sectionColors.ts|section_color_token|../constants||
|remotion/src/v2/AutomaticInstagramCardV2.tsx|AUTOMATIC_IG_V2_W, AUTOMATIC_IG_V2_H, AutomaticInstagramCardV2Schema, aspectOf, resolveCardLayout, planGrowth, planText, AutomaticInstagramCardV2|../shared/Grain, ./components, ./fit, ./fonts, ./text, ./tokens, react, remotion, zod|post|
|remotion/src/v2/EditorialReelV2.tsx|EditorialReelV2Schema, REEL_V2_OUTRO_FRAMES, computeLayout, EditorialReelV2, ReelCoverV2|../shared/Grain, ./components, ./fit, ./fonts, ./motion, ./text, ./tokens, @remotion/media, react, remotion, zod||
|remotion/src/v2/FacebookOgCardV2.tsx|FB_OG_V2_W, FB_OG_V2_H, FacebookOgCardV2Schema, FacebookOgCardV2|../shared/Grain, ./components, ./fit, ./fonts, ./text, ./tokens, react, remotion, zod||
|remotion/src/v2/components.tsx|runs, Headline, Rule, SectionLabel, Wordmark, Deck, maskInset, camera|./fit, ./motion, ./text, ./tokens, react, remotion||
|remotion/src/v2/emphasis.tsx|markData, markPhrase, EmphText|./text, react||
|remotion/src/v2/fit.ts|ctxFor, fontString, measure, wrap, fit|./tokens||
|remotion/src/v2/fonts.ts|loadOnce, useV2FontsReady|./tokens, react, remotion||
|remotion/src/v2/motion.ts|EASE, SPRING, p, sp, mix|remotion||
|remotion/src/v2/newscast/NightlyNewscastV3.tsx|activeEvent, activeShot, storyLayout, tagFor, splitByShot, NightlyNewscastV3|../fit, ../fonts, ../motion, ./primitives, ./schema, @remotion/media, react, remotion||
|remotion/src/v2/newscast/primitives.tsx|P, G, CONTENT_W, alpha, font, caps, rise, Hud|../fit, ../motion, ../tokens, ./schema, @remotion/media, react, remotion||
|remotion/src/v2/newscast/schema.ts|FAMILY, NightlyNewscastV3Schema|zod||
|remotion/src/v2/newscast5/Cover.tsx|NewscastCoverV5|../fit, ../fonts, ../newscast/primitives, ./schema, ./shots, ./theme, react, remotion||
|remotion/src/v2/newscast5/NightlyNewscastV5.tsx|activeShot, NightlyNewscastV5|../fit, ../fonts, ../motion, ./laRioja, ./schema, ./shots, ./theme, ./transitions, ./typeLayers, @remotion/media, react, remotion||
|remotion/src/v2/newscast5/laRioja.ts|LA_RIOJA_VIEW, LA_RIOJA_CAPITAL, LA_RIOJA_PATH|||
|remotion/src/v2/newscast5/schema.ts|NightlyNewscastV5Schema|zod||
|remotion/src/v2/newscast5/shots.tsx|pose, punch, BlurFill, PhotoShot, MapShot, Texture|../fit, ../motion, ./laRioja, ./schema, ./theme, @remotion/media, react, remotion||
|remotion/src/v2/newscast5/theme.ts|C5, L, CONTENT_W5, SANS, SERIF, GRADE, alpha, sans|../tokens, react||
|remotion/src/v2/newscast5/transitions.tsx|TRANSITION_FRAMES, Transition5|../motion, ./schema, ./shots, ./theme, ./typeLayers, react, remotion||
|remotion/src/v2/newscast5/typeLayers.tsx|Hud5, HeadlineSystem5, Strip5, splitValue, counted, Inserts5, KineticCaptions, Scrims5|../fit, ../motion, ../newscast/primitives, ./schema, ./shots, ./theme, react, remotion||
|remotion/src/v2/register.tsx|V2Compositions|./AutomaticInstagramCardV2, ./EditorialReelV2, ./FacebookOgCardV2, ./newscast/NightlyNewscastV3, ./newscast5/Cover, ./newscast5/NightlyNewscastV5, ./social/ManualStoryTemplate, ./social/MorningBriefV2, ./social/NightlyNewscastV2, ./social/ServiceCardV2, ./social/StoryV2, ./social/WeeklyRecapV2, ./tokens, react, remotion|post|
|remotion/src/v2/social/ManualStoryTemplate.tsx|ManualStoryTemplate|../fonts, ../tokens, ./chrome, react, remotion|post|
|remotion/src/v2/social/MorningBriefV2.tsx|MorningBriefV2Schema, MorningBriefV2|../emphasis, ../fit, ../fonts, ../tokens, ./ServicePieces, ./chrome, react, remotion, zod||
|remotion/src/v2/social/NightlyNewscastV2.tsx|NightlyNewscastV2Schema, NEWSCAST, newscastTimeline, NightlyNewscastV2|../../shared/Grain, ../fit, ../fonts, ../motion, ../tokens, ./chrome, @remotion/media, react, remotion, zod||
|remotion/src/v2/social/ServiceCardV2.tsx|ServiceCardV2|../fonts, ../tokens, ./ServicePieces, ./StoryV2, react, remotion|post|
|remotion/src/v2/social/ServicePieces.tsx|PLATE_SAFE, PlateStatus, ServicePiecesSchema, THEMES, PlateBackdrop, TagPair, seeded, ServicePlate|../emphasis, ../fit, ../tokens, ./chrome, react, remotion, zod|post|
|remotion/src/v2/social/StoryV2.tsx|StoryV2Schema, StoryV2|../emphasis, ../fit, ../fonts, ../tokens, ./ServicePieces, ./chrome, react, remotion, zod|post|
|remotion/src/v2/social/WeeklyRecapV2.tsx|WeeklyRecapV2Schema, RECAP, recapDuration, WeeklyRecapV2|../../shared/Grain, ../fit, ../fonts, ../motion, ../tokens, ./chrome, react, remotion, zod||
|remotion/src/v2/social/chrome.tsx|STORY, caps, serif, display, Brand, Tab, StoryMasthead, StoryCta|../../shared/Grain, ../tokens, react, remotion||
|remotion/src/v2/text.ts|tokenize, splitByLines, displayTitle, sentenceCase|||
|remotion/src/v2/tokens.ts|V2_FONT_SANS, V2_FONT_SERIF, C, normalizeSectionKey, sectionStyle, rgba, REEL, IG|../constants||
|run_24x7.py|run_step, run_cycle, main|__future__, datetime, dotenv, os, signal, sys, threading, time, utils|subprocess|
|run_all.py|run_script, main|__future__, dotenv, os, sys, time, utils||
|scraping/__init__.py||||
|scraping/base_fenix.py|scrap_links_result, article_url, scrap_noticia_result, has_riojan_link|bs4, os, re, requests, scraping, shutil, unicodedata, utils|requests, safe_get|
|scraping/base_infobae.py|scrap_links_result, scrap_noticia_result|bs4, json, os, re, requests, shutil, time, urllib, utils|requests, safe_get|
|scraping/base_judiciales.py|scrap_links_result, scrap_noticia_result|bs4, email, os, re, requests, shutil, urllib, utils, xml|requests, safe_get|
|scraping/base_mediosrioja.py|scrap_links_result, scrap_noticia_result|bs4, email, os, re, requests, shutil, unicodedata, urllib, utils, xml|requests, safe_get|
|scraping/base_nuevarioja.py|scrap_links_result, scrap_links, scrap_noticia_result, scrap_noticia|bs4, os, re, requests, scraping, shutil, urllib, utils|post, requests, safe_get|
|scraping/base_paparazzi.py|scrap_links_result, scrap_noticia_result|bs4, os, re, requests, shutil, time, urllib, utils|post, requests, safe_get|
|scraping/base_tiempopopular.py|scrap_links_result, scrap_links, scrap_noticia_result, scrap_noticia|bs4, os, re, requests, scraping, shutil, urllib, utils|post, requests, safe_get|
|scraping/deportes/__init__.py||||
|scraping/deportes/links_scraper.py|scrap_links, scrap_links_result|scraping||
|scraping/deportes/noticia_scraper.py|scrap_noticia, scrap_noticia_result|scraping||
|scraping/interior/__init__.py||||
|scraping/interior/links_scraper.py|scrap_links, scrap_links_result|scraping||
|scraping/interior/noticia_scraper.py|scrap_noticia, scrap_noticia_result|scraping||
|scraping/locales/__init__.py||||
|scraping/locales/links_scraper.py|scrap_links, scrap_links_result|scraping||
|scraping/locales/noticia_scraper.py|scrap_noticia, scrap_noticia_result|scraping||
|scraping/policiales/__init__.py||||
|scraping/policiales/links_scraper.py|scrap_links, scrap_links_result|scraping||
|scraping/policiales/noticia_scraper.py|scrap_noticia, scrap_noticia_result|scraping||
|scraping/runner.py|run_section|__future__, os, time, typing, utils|fetch, load_json|
|scraping/video_embeds.py|youtube_embed|__future__, re, requests, utils|requests|
|scripts/backfill_story_index.py|build_report, apply_report, main|__future__, argparse, dotenv, editorial_context, json, os, pathlib, requests, sys, utils|post, requests, safe_request|
|scripts/benchmark_static_render.py|run_benchmark, main|PIL, __future__, argparse, dotenv, io, json, os, sys, time, utils||
|scripts/build_newscast_geo.py|fold, main|__future__, argparse, json, math, os, sys, unicodedata||
|scripts/clear_auto_story_keys.py|cms_posts_with_story_key, clear_local, main|__future__, argparse, datetime, dotenv, editorial_context, json, os, pipeline, requests, sqlite3, sys, time, utils|post, requests, sqlite3|
|scripts/fb_groups_cookies.py|parse, main|__future__, argparse, json, meta, os, sys||
|scripts/fb_groups_credentials.py|main|__future__, getpass, os, sys||
|scripts/fb_groups_list.py|main|__future__, argparse, dotenv, json, meta, os, re, sys||
|scripts/fb_groups_login.py|write, buttons, step_of, handle_input, main|__future__, argparse, dotenv, json, meta, os, sys, time||
|scripts/fb_groups_probe.py|main|__future__, argparse, dotenv, json, meta, os, scripts, sys||
|scripts/generate_visual_contact_sheet.py|main|PIL, __future__, dotenv, io, layout, os, sys, utils||
|scripts/growth_visual_preview.py|synthetic_photo, main|PIL, __future__, argparse, dotenv, hashlib, io, json, layout, os, psutil, shutil, sys, tempfile, time|post|
|scripts/install_newscast_aligner.py|main|__future__, argparse, dotenv, hashlib, os, requests, shutil, sys, tempfile, utils, zipfile|requests|
|scripts/newscast_inspect.py|frame_at, reels_ui, sheet, motion_profile, static_spans, silences, main|PIL, __future__, argparse, dotenv, json, os, re, subprocess, sys, tempfile, utils|subprocess|
|scripts/newscast_metrics.py|fetch, duration, main|__future__, argparse, dotenv, json, meta, os, requests, subprocess, sys, utils|fetch, requests, subprocess|
|scripts/run_nightly_newscast.ps1||||
|scripts/run_ops_task.ps1||||
|scripts/start_24x7_production.ps1|||post|
|scripts/start_manual_video_ui.ps1||||
|scripts/verify_ci_safety.py|verify_dry_run, verify_tracked_paths, verify_secrets, main|__future__, argparse, json, pathlib, re, subprocess, sys|subprocess|
|scripts/visual_v2_gallery.py|build_jobs, postprocess, write_html, main|PIL, __future__, argparse, dotenv, html, json, layout, openIA, os, pathlib, subprocess, sys, utils|subprocess|
|select_publish_batch.py|main|dotenv, os, sys, utils||
|sources/__init__.py||||
|sources/cache.py|content_hash, get_cache_entry, find_duplicate_url, upsert_cache_item, recent_items_for_source|__future__, editorial_context, hashlib, json, pathlib, sources, utils||
|sources/contract.py|OfficialSourceItem|__future__, dataclasses||
|sources/fetch_state.py|get_fetch_state, set_fetch_state, seconds_since_last_fetch, is_due|__future__, datetime, editorial_context, pathlib, time||
|sources/http_client.py|SourceFetchError, FetchResult, fetch|__future__, dataclasses, requests, sources, time, urllib, utils|fetch, requests, safe_get|
|sources/metrics.py|record_fetch|__future__, editorial_context, pathlib, time|requests|
|sources/probe.py|probe_source|__future__, sources|fetch|
|sources/registry.py|SourceDefinition, load_registry, get_source, enabled_sources|__future__, dataclasses, json, pathlib, utils||
|sources/selector.py|select_sources|__future__, editorial_context, pathlib, sources||
|sources/strategies/__init__.py||||
|sources/strategies/html_index.py|parse_html_index|__future__, bs4, re, sources, urllib, utils||
|sources/strategies/json_api.py|parse_wordpress_json, parse_neotec_json|__future__, html, json, re, sources, utils|post|
|sources/strategies/rss.py|parse_rss|__future__, re, sources, utils, xml||
|sources/sync.py|SyncReport, sync_source|__future__, dataclasses, pathlib, sources, utils|fetch|
|test_scraper.py|image_to_base64, run_scraping, generate_html, main|base64, datetime, dotenv, json, os, requests, scraping, sys, webbrowser|requests|
|utils/__init__.py||||
|utils/ai_client.py|AIClientError, chat_completion|__future__, editorial_context, google, os, time, typing|chat_completion, generate_content|
|utils/alerts.py|alert_outbox_path, alert_state_path, sanitize_alert_value, process_snapshot, deliver_pending, monitor_operational_state, alert_test|__future__, copy, os, pathlib, re, requests, shutil, time, typing, utils, uuid|load_json, post, requests, safe_request, update_json|
|utils/article_media.py|parse_article_page, fetch_article|__future__, html, re, requests, utils|requests, safe_get|
|utils/canary.py|canary_state_path, default_publishers, default_cleanupers, run_canary|__future__, copy, hashlib, json, meta, os, pathlib, pipeline, requests, time, typing, utils|load_json, requests, update_json|
|utils/category_performance.py|promotion_enabled, load_category_performance, is_strong_performing_category|__future__, os, utils|load_json|
|utils/classifier.py|ClassificationResult, clasificar_con_resultado, clasificar|dataclasses, os, time, utils|chat_completion|
|utils/comment_replies.py|mode, max_per_day, is_candidate, load_state, replies_today, validate_reply, propose_reply, article_text|__future__, bs4, json, meta, os, re, time, unicodedata, utils|chat_completion, load_json, safe_get, update_json|
|utils/config.py|ConfigIssue, ConfigReport, validate_config, config_inventory, safe_config_snapshot, diagnose_environment|__future__, dataclasses, datetime, importlib, os, shutil, subprocess, sys, typing, urllib, utils|requests, subprocess|
|utils/deployment.py|DeploymentMode, DeploymentPlan, deployment_plan, stage_environment, instagram_max_per_cycle, configuration_fingerprint, current_commit_sha, deployment_metadata|__future__, dataclasses, enum, functools, hashlib, json, os, pathlib, subprocess, typing|subprocess|
|utils/durable_queue.py|durable_item_id, DurableQueue|__future__, copy, hashlib, os, time, typing, utils|load_json, update_json|
|utils/editorial_policy.py|FallbackDecision, evaluate_fallback_policy, evaluate_web_fallback|__future__, dataclasses, os, unicodedata, utils||
|utils/editorial_priority.py|normalize_category, item_category, item_source, priority_value, is_breaking, item_is_breaking, group_key, priority_interleave|__future__, collections, unicodedata||
|utils/editorial_router.py|detect_riojan_link, compute_topic_key, RoutingDecision, evaluate_routing, apply_routing, report_routing, list_candidates, manual_automatic_candidates|__future__, copy, dataclasses, hashlib, re, time, typing, unicodedata, utils, uuid|load_json, update_json, update_json_files|
|utils/facebook_reconcile.py|build_facebook_report, apply_facebook_decisions|__future__, collections, copy, hashlib, json, os, pathlib, requests, time, typing, utils|load_json, requests, update_json|
|utils/fb_groups.py|enabled, dry_run, state_path, load_state, active_hours, in_active_hours, config, localities_for|__future__, datetime, functools, json, os, random, re, time, unicodedata, utils|load_json, post, update_json|
|utils/file_manager.py|JsonStateError, JsonReadError, JsonWriteError, JsonCorruptionError, JsonLockTimeout, FileLock, MultiFileLock, load_json|__future__, contextlib, copy, datetime, json, os, pathlib, psutil, shutil, tempfile, time, typing, uuid|load_json, save_json, update_json, update_json_files|
|utils/gov_tags.py|enabled, person_aliases, handles_for, tags_used_last_24h, select_tags, caption_line, image_user_tags, reel_user_tags|__future__, functools, json, os, re, time, unicodedata, utils||
|utils/growth_image_rules.py|growth_image_rules_enabled, visual_section, refine_highlight_terms, detect_panels, recompose_for_slot, wrap_headline, fit_headline|PIL, __future__, collections, functools, openIA, os, re, unicodedata||
|utils/growth_measurement.py|growth_metrics_enabled, cohort_for, update_cohorts, load_inventory, growth_report, due_for_cohort|__future__, collections, datetime, os, statistics, time, utils|load_json|
|utils/heartbeat.py|heartbeat_path, write_heartbeat, heartbeat_snapshot, collect_queue_metrics|__future__, datetime, os, pathlib, time, typing, utils|load_json, save_json|
|utils/ig_location.py|enabled, location_id_for|__future__, functools, json, os, re, unicodedata, utils||
|utils/image_processor.py|download_image, process_image, optimize_image, apply_watermark|PIL, io, os, requests, tempfile, utils|requests, safe_get|
|utils/judicial_sources.py|JudicialAssessment, is_judicial, min_score, assess_judicial|__future__, dataclasses, json, os, re, time, utils|chat_completion|
|utils/jwplayer.py|media_id, alternative_mp4|__future__, re, requests, utils|requests, safe_get|
|utils/kpis.py|record_media_insights, followers_snapshot_due, record_followers_snapshot, weekly_report|__future__, datetime, time, typing, utils|fetch, load_json, update_json|
|utils/logging_setup.py|redact_secrets, SecretRedactionFilter, setup_logger|__future__, logging, os, re, utils||
|utils/mailer.py|configured, send_email|__future__, email, os, smtplib, ssl, utils||
|utils/manual_post_queue.py|save_post_draft, record_published, load_post_state|__future__, pipeline, time, utils|load_json, update_json, update_json_files|
|utils/manual_video_queue.py|detect_platform, is_http_url, is_probable_direct_video_url, build_video_item, enqueue_video, save_video_draft, load_video_state|__future__, copy, os, time, urllib, utils|load_json, update_json|
|utils/media_library.py|ingest_image_bytes, get_asset, get_asset_thumbnail_path, mark_asset_used, unmark_asset_used, cleanup_expired_assets, search_library|PIL, __future__, copy, hashlib, io, os, pathlib, time, typing, unicodedata, utils, uuid|load_json, update_json|
|utils/native_story.py|enabled, dry_run, include_reels, max_per_cycle, max_per_day, max_attempts, lookback_hours, min_age_seconds|PIL, __future__, io, json, os, re, string, tempfile, time, urllib, utils|load_json, post, safe_get, update_json|
|utils/news_dedup.py|normalize_tokens, jaccard, text_candidates, title_candidates, item_similarity, find_duplicate, duplicate_reason|os, re, typing, unicodedata||
|utils/news_filters.py|is_blocked|datetime, os, utils|update_json|
|utils/newscast_align.py|aligner_dir, aligner_status, fold, number_words, spoken_forms, Token, Alignment, map_words|__future__, dataclasses, difflib, hashlib, json, os, re, subprocess, tempfile, time, unicodedata, utils|subprocess|
|utils/newscast_library.py|library_path, media_root, key_for, classify, store_photo, refresh, entries, remember|PIL, __future__, hashlib, os, re, shutil, time, unicodedata, utils|fetch, load_json, update_json|
|utils/newscast_v3.py|visual_version, ms_to_frame, ScriptV3, repair_short_title, status_drift, derive_hook, same_event_ok, validate_script_v3|PIL, __future__, dataclasses, datetime, google, hashlib, json, os, pipeline, re, shutil, subprocess, tempfile, time, utils|chat_completion, generate_content, load_json, subprocess|
|utils/newscast_v5.py|opening_style, write_script_v5, locate, Tightened, detect_silences, tighten_voice, base_mode, detail_zoom|__future__, array, dataclasses, datetime, functools, json, math, os, re, shutil, subprocess, tempfile, time, utils, wave|subprocess|
|utils/nightly_newscast.py|flag, load_state, mark_day, note_attempt, date_label, Candidate, is_sensitive, parse_article_body|PIL, __future__, base64, bs4, dataclasses, datetime, google, hashlib, json, math, meta, os, pipeline, re, requests, shutil, sqlite3, subprocess, tempfile, time, unicodedata, utils, wave|chat_completion, fetch, generate_content, load_json, requests, safe_get, sqlite3, subprocess, update_json|
|utils/operation_result.py|OperationResult|__future__, dataclasses, typing, utils||
|utils/ops_report.py|scan_logs, publications, growth, reach, sources, service_sources, token_expiry, disk|__future__, collections, datetime, glob, html, json, os, re, requests, shutil, sqlite3, time, utils|chat_completion, load_json, requests, sqlite3, update_json|
|utils/paparazzi_reels.py|reel_dedup_key, render_reel_item, publish_facebook_reel, delete_reel_upload, publish_paparazzi_reel_as_instagram_post, publish_paparazzi_reel|__future__, meta, os, time, utils|load_json, update_json|
|utils/paparazzi_relevance.py|RelevanceResult, score_relevance, score_international_impact|dataclasses, os, time, utils|chat_completion|
|utils/paparazzi_video_jobs.py|local_reel_expected, ingest, transition, recover_interrupted, expire_stale, pending_jobs|__future__, os, time, utils|load_json, post, update_json|
|utils/paths.py|data_dir, logs_dir, output_dir, photos_dir, derived_dir, data_path, log_path|__future__, os, pathlib||
|utils/preflight.py|check_sources, check_gemini, check_r2, check_cms, check_facebook, check_instagram, check_filesystem, check_supervisor|__future__, bs4, concurrent, contextlib, datetime, google, json, os, pathlib, requests, scraping, shutil, socket, tempfile, time, typing, urllib, utils, uuid|generate_content, load_json, requests, save_json, update_json|
|utils/premium_contract.py|SlideLimitError, DuplicateSlideTypeError, new_slide, new_package, validate_highlight_terms, validate_package, add_slide, remove_slide|__future__, re, time, typing, unicodedata, uuid||
|utils/premium_importer.py|parse_chatgpt_payload, import_chatgpt_package|__future__, json, utils||
|utils/premium_post_queue.py|create_draft, save_package, get_package, list_packages, update_package_fields|__future__, copy, time, utils|load_json, update_json|
|utils/premium_publisher.py|publish_package, retry_channel|__future__, meta, os, time, utils||
|utils/premium_renderer.py|render_slide, render_package, render_package_bytes, default_asset_resolver, default_asset_path_resolver, render_package_remotion, render_package_with_engine|PIL, __future__, io, layout, os, re, unicodedata, utils|load_json|
|utils/process_runner.py|run_stage_process|__future__, os, pathlib, subprocess, sys, tempfile, time, utils|subprocess|
|utils/publish_selection.py|paparazzi_video_only_enabled, infobae_video_only_enabled, local_video_reel_enabled, video_reels_enabled, is_international, is_video_only_paparazzi, is_video_only_infobae, is_reel_only_item|__future__, os, time, unicodedata, utils, uuid|load_json, post, update_json|
|utils/publish_throttle.py|throttle|os, random, time, utils||
|utils/queue_cutover.py|build_cutover_report, build_latest_window_report, apply_latest_window, apply_cutover, build_social_reset_report, apply_social_reset|__future__, copy, datetime, hashlib, json, os, pathlib, time, typing, utils|load_json, update_json_files|
|utils/queue_events.py|compact_item, events_path, record_queue_event, record_queue_events|__future__, copy, os, time, utils, uuid|update_json|
|utils/r2_storage.py|reset_client, is_configured, upload_file_detailed, upload_file, upload_temp, delete_detailed, delete|__future__, boto3, botocore, mimetypes, os, pathlib, time, urllib, utils, uuid||
|utils/reel_editorial_score.py|ReelScoreDecision, reel_score_enabled, min_score, score_reel_candidate|__future__, dataclasses, json, os, time, utils|chat_completion|
|utils/remotion_renderer.py|ensure_render_server, RemotionRenderError, remotion_available, resolve_engine, render_still|__future__, json, os, psutil, requests, shutil, subprocess, tempfile, threading, time, utils, uuid|post, requests, subprocess|
|utils/safe_http.py|UnsafeURLError, validate_public_http_url, safe_request, safe_get, safe_head|__future__, ipaddress, requests, socket, urllib|requests, safe_get, safe_request|
|utils/same_event.py|EventCheck, enabled, recent_candidates, assess_same_event, valid_anchor, superseded_keys, is_superseded, drop_superseded|__future__, dataclasses, json, os, re, time, unicodedata, utils|chat_completion, load_json|
|utils/scraper_contract.py|LinkScrapeResult, ArticleScrapeResult, request_error_details|__future__, dataclasses, requests, utils|requests|
|utils/service_data.py|ServiceDataError, Weather, parse_present_weather, parse_forecast, fetch_weather, parse_cap, fetch_alerts, parse_dollar|__future__, bs4, dataclasses, datetime, html, io, json, re, requests, sqlite3, unicodedata, utils, xml, zipfile|fetch, post, requests, safe_get, sqlite3|
|utils/service_posts.py|plate_words, plate_props, payment_props, payment_caption, due_payments, quake_props, quake_caption, due_quakes|PIL, __future__, datetime, io, meta, os, tempfile, time, utils|fetch, post|
|utils/social_caption.py|build_instagram_caption|__future__, os, re, utils||
|utils/social_formats.py|flag, load_state, update_state, weather_story, fetch_alerts_cached, alert_story, dollar_story, holidays_story|PIL, __future__, datetime, io, json, meta, os, re, sqlite3, subprocess, tempfile, time, unicodedata, utils|fetch, load_json, sqlite3, subprocess, update_json|
|utils/social_queue.py|item_identity, platform_state, bootstrap_not_before, is_too_old_for_bootstrap, enqueue_many, enqueue, get_pending, claim|__future__, os, time, typing, utils|load_json, update_json|
|utils/social_time.py|now_ar, today_ar, day_label, range_label, hhmm, in_window, quiet_hours|__future__, datetime||
|utils/stage_result.py|StageStatus, StageResult, result_from_counts, aggregate_results, emit_stage_result, read_stage_result, parse_stage_result_output|__future__, dataclasses, enum, json, os, pathlib, sys, tempfile, typing||
|utils/story_publisher.py|instagram_enabled, facebook_enabled, max_per_day, manual_post_stories, in_quiet_hours, load_state, stories_today, already_done|PIL, __future__, datetime, io, meta, os, tempfile, time, unicodedata, utils|load_json, post, safe_get, update_json|
|utils/story_updates.py|fold, facts, same_event, find_change, phrase, update_candidates, facebook_message|__future__, re, time, unicodedata, utils|load_json, post|
|utils/upload_validation.py|InvalidUploadError, validate_upload_content|PIL, __future__, io, os||
|utils/url_normalization.py|canonical_url, url_hash|hashlib, urllib||
|utils/video_renderer.py|ReelTemplateUnavailable, check_ffmpeg, check_ytdlp, new_render_id, get_source_video, render_overlay, get_video_duration, get_media_size|PIL, __future__, io, json, openIA, os, requests, shutil, subprocess, urllib, utils, uuid|post, requests, safe_get, subprocess|
|utils/visual_style.py|automatic_manual_visual_style_enabled, reel_cinematic_visual_style_enabled, uses_manual_publication_visual_style|__future__, collections, os||
|utils/visual_v2_props.py|phrase_in_title, highlight_terms_for, locality_for, strip_places, deck_for, reel_deck_from_caption, reel_credit, reel_props_v2|__future__, collections, datetime, layout, openIA, re, unicodedata, urllib||
|utils/visual_version.py|VisualVersionDecision, composition_for, resolve_visual_version|__future__, collections, dataclasses, os, utils||
|utils/wa_join_story.py|enabled, join_url, state_path, due, mark, compose, write_image|PIL, __future__, datetime, os, tempfile, urllib, utils|load_json, update_json|
|utils/web_feed.py|section_slug, plain_text, clean_title, build_most_viewed, most_viewed_media, build_updates, build_stories, build_breaking|__future__, datetime, editorial_context, json, meta, os, re, requests, tempfile, time, unicodedata, utils|fetch, load_json, requests, update_json|
|utils/whatsapp_feed.py|enabled, dry_run, group_jid, channel_jid, max_age_seconds, max_per_cycle, max_attempts, state_path|PIL, __future__, base64, io, json, os, time, urllib, utils|load_json, safe_get, update_json|
|utils/x_video_reels.py|feed_path, read_feed, ingest, recover_interrupted, pending_jobs, fetch_x_metadata, salta_reason, build_news_item|__future__, datetime, json, openIA, os, pathlib, re, subprocess, time, urllib, utils|load_json, post, subprocess, update_json|
|video_reel_manager.py|validate_bind_host, validate_local_request_headers, VideoReelHandler, main|__future__, argparse, base64, dotenv, http, ipaddress, json, meta, openIA, os, pipeline, re, sys, threading, time, urllib, utils, uuid, webbrowser|fetch, safe_get|
|whatsapp/wa.mjs|args, writeJson, withTimeout, openSocket, close, login, connected, info|@whiskeysockets/baileys, node:fs, node:path, node:url, pino, qrcode|sendMessage|
