--
-- PostgreSQL database dump
--

\restrict HBzS69UuWpPgiETnkvfQeS93FcMr0DJb6ly7OttHgikF2OqhyICuHxOAhzcxJwy

-- Dumped from database version 16.11
-- Dumped by pg_dump version 17.7 (Debian 17.7-0+deb13u1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.profiles_profilestatushistory DROP CONSTRAINT IF EXISTS profiles_profilestat_profile_id_c571c2e1_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.profiles_profilestatushistory DROP CONSTRAINT IF EXISTS profiles_profilestat_changed_by_id_661a46f2_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.profiles_profiledocument DROP CONSTRAINT IF EXISTS profiles_profiledocu_uploaded_by_id_f2353aa5_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.profiles_profiledocument DROP CONSTRAINT IF EXISTS profiles_profiledocu_profile_id_ecfa255e_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.profiles_profile DROP CONSTRAINT IF EXISTS profiles_profile_created_by_id_13e71bd0_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.profiles_profile DROP CONSTRAINT IF EXISTS profiles_profile_client_id_86bcf235_fk_clients_client_id;
ALTER TABLE IF EXISTS ONLY public.profiles_profile DROP CONSTRAINT IF EXISTS profiles_profile_assigned_to_id_0a9d5d7a_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.notifications_notificationpreference DROP CONSTRAINT IF EXISTS notifications_notifi_user_id_7cfb3d3a_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.notifications_notification DROP CONSTRAINT IF EXISTS notifications_notifi_template_id_4027a99c_fk_notificat;
ALTER TABLE IF EXISTS ONLY public.notifications_notification DROP CONSTRAINT IF EXISTS notifications_notifi_recipient_id_d055f3f0_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.notifications_notificationtemplate DROP CONSTRAINT IF EXISTS notifications_notifi_created_by_id_6cc57002_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.notifications_notification DROP CONSTRAINT IF EXISTS notifications_notifi_content_type_id_74ab3a2c_fk_django_co;
ALTER TABLE IF EXISTS ONLY public.notifications_emaillog DROP CONSTRAINT IF EXISTS notifications_emaill_notification_id_38606bb7_fk_notificat;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationcomment DROP CONSTRAINT IF EXISTS evaluations_evaluati_user_id_dd59b72e_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationquestion DROP CONSTRAINT IF EXISTS evaluations_evaluati_template_id_657e2982_fk_evaluatio;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationanswer DROP CONSTRAINT IF EXISTS evaluations_evaluati_question_id_de33675f_fk_evaluatio;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationtemplate DROP CONSTRAINT IF EXISTS evaluations_evaluati_profile_id_25542dbb_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationanswer DROP CONSTRAINT IF EXISTS evaluations_evaluati_evaluation_id_e69cdf5c_fk_evaluatio;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationcomment DROP CONSTRAINT IF EXISTS evaluations_evaluati_evaluation_id_0f9d5c40_fk_evaluatio;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationtemplate DROP CONSTRAINT IF EXISTS evaluations_evaluati_created_by_id_7bb91c05_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.evaluations_candidateevaluation DROP CONSTRAINT IF EXISTS evaluations_candidat_template_id_a5eecbd4_fk_evaluatio;
ALTER TABLE IF EXISTS ONLY public.evaluations_candidateevaluation DROP CONSTRAINT IF EXISTS evaluations_candidat_reviewed_by_id_f228a9f2_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.evaluations_candidateevaluation DROP CONSTRAINT IF EXISTS evaluations_candidat_candidate_id_1240d93f_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.evaluations_candidateevaluation DROP CONSTRAINT IF EXISTS evaluations_candidat_assigned_by_id_6ba8153a_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.documents_generateddocument DROP CONSTRAINT IF EXISTS documents_generatedd_template_id_2929174a_fk_documents;
ALTER TABLE IF EXISTS ONLY public.documents_generateddocument DROP CONSTRAINT IF EXISTS documents_generatedd_profile_id_8f05cb1a_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.documents_generateddocument DROP CONSTRAINT IF EXISTS documents_generatedd_parent_document_id_79b21f36_fk_documents;
ALTER TABLE IF EXISTS ONLY public.documents_generateddocument DROP CONSTRAINT IF EXISTS documents_generatedd_generated_by_id_694e5b24_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.documents_generateddocument DROP CONSTRAINT IF EXISTS documents_generatedd_candidate_id_7391b3da_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.documents_documenttemplate DROP CONSTRAINT IF EXISTS documents_documentte_created_by_id_fce09d26_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.documents_documentsharelink DROP CONSTRAINT IF EXISTS documents_documentsh_created_by_id_f55d9d85_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.documents_documentsharelink DROP CONSTRAINT IF EXISTS documents_documentsh_candidate_id_1c0f0563_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.documents_documentlog DROP CONSTRAINT IF EXISTS documents_documentlog_user_id_aab1c269_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.documents_documentlog DROP CONSTRAINT IF EXISTS documents_documentlo_document_id_9401ca14_fk_documents;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_periodictask DROP CONSTRAINT IF EXISTS django_celery_beat_p_solar_id_a87ce72c_fk_django_ce;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_periodictask DROP CONSTRAINT IF EXISTS django_celery_beat_p_interval_id_a8ca27da_fk_django_ce;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_periodictask DROP CONSTRAINT IF EXISTS django_celery_beat_p_crontab_id_d3cba168_fk_django_ce;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_periodictask DROP CONSTRAINT IF EXISTS django_celery_beat_p_clocked_id_47a69f82_fk_django_ce;
ALTER TABLE IF EXISTS ONLY public.django_admin_log DROP CONSTRAINT IF EXISTS django_admin_log_user_id_c564eba6_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.django_admin_log DROP CONSTRAINT IF EXISTS django_admin_log_content_type_id_c4bce8eb_fk_django_co;
ALTER TABLE IF EXISTS ONLY public.clients_sharedlink DROP CONSTRAINT IF EXISTS clients_sharedlink_created_by_id_064ae660_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.clients_sharedlink DROP CONSTRAINT IF EXISTS clients_sharedlink_client_id_99160dde_fk_clients_client_id;
ALTER TABLE IF EXISTS ONLY public.clients_contactperson DROP CONSTRAINT IF EXISTS clients_contactperson_client_id_202b5343_fk_clients_client_id;
ALTER TABLE IF EXISTS ONLY public.clients_client DROP CONSTRAINT IF EXISTS clients_client_created_by_id_c8f840e4_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.clients_client DROP CONSTRAINT IF EXISTS clients_client_assigned_to_id_c92fc76e_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatedocument DROP CONSTRAINT IF EXISTS candidates_candidate_uploaded_by_id_c1694b33_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.candidates_candidateprofile DROP CONSTRAINT IF EXISTS candidates_candidate_profile_id_dced7f64_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatenote DROP CONSTRAINT IF EXISTS candidates_candidate_created_by_id_824ee4b7_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.candidates_candidate DROP CONSTRAINT IF EXISTS candidates_candidate_created_by_id_6646b89f_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatestatushistory DROP CONSTRAINT IF EXISTS candidates_candidate_changed_by_id_875e918f_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.candidates_candidateprofile DROP CONSTRAINT IF EXISTS candidates_candidate_candidate_id_f62c56b2_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatedocument DROP CONSTRAINT IF EXISTS candidates_candidate_candidate_id_6a02b421_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatestatushistory DROP CONSTRAINT IF EXISTS candidates_candidate_candidate_id_674444ad_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatenote DROP CONSTRAINT IF EXISTS candidates_candidate_candidate_id_26e6c7d0_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.candidates_candidate DROP CONSTRAINT IF EXISTS candidates_candidate_assigned_to_id_26305a96_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.auth_permission DROP CONSTRAINT IF EXISTS auth_permission_content_type_id_2f476e4b_fk_django_co;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissions_group_id_b120cbf9_fk_auth_group_id;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissio_permission_id_84c5c92e_fk_auth_perm;
ALTER TABLE IF EXISTS ONLY public.ai_services_profilegeneration DROP CONSTRAINT IF EXISTS ai_services_profileg_profile_id_876cd86e_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.ai_services_profilegeneration DROP CONSTRAINT IF EXISTS ai_services_profileg_created_by_id_7b54ba17_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.ai_services_cvanalysis DROP CONSTRAINT IF EXISTS ai_services_cvanalys_created_by_id_825971b2_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.ai_services_cvanalysis DROP CONSTRAINT IF EXISTS ai_services_cvanalys_candidate_id_79282286_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.ai_services_candidateprofilematching DROP CONSTRAINT IF EXISTS ai_services_candidat_profile_id_15b8c406_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.ai_services_candidateprofilematching DROP CONSTRAINT IF EXISTS ai_services_candidat_created_by_id_b20427b1_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.ai_services_candidateprofilematching DROP CONSTRAINT IF EXISTS ai_services_candidat_candidate_id_0a722bba_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.ai_services_aiprompttemplate DROP CONSTRAINT IF EXISTS ai_services_aiprompt_created_by_id_6bb3bf04_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.ai_services_ailog DROP CONSTRAINT IF EXISTS ai_services_ailog_profile_id_9ca37259_fk_profiles_profile_id;
ALTER TABLE IF EXISTS ONLY public.ai_services_ailog DROP CONSTRAINT IF EXISTS ai_services_ailog_created_by_id_c7a0754b_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.ai_services_ailog DROP CONSTRAINT IF EXISTS ai_services_ailog_candidate_id_204f0c92_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.ai_services_aiconfiguration DROP CONSTRAINT IF EXISTS ai_services_aiconfig_updated_by_id_9d3e232a_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.ai_services_aianalysishistory DROP CONSTRAINT IF EXISTS ai_services_aianalys_profile_id_68304c8a_fk_profiles_;
ALTER TABLE IF EXISTS ONLY public.ai_services_aianalysishistory DROP CONSTRAINT IF EXISTS ai_services_aianalys_created_by_id_c8fce608_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.ai_services_aianalysishistory DROP CONSTRAINT IF EXISTS ai_services_aianalys_candidate_id_32114389_fk_candidate;
ALTER TABLE IF EXISTS ONLY public.accounts_useractivity DROP CONSTRAINT IF EXISTS accounts_useractivity_user_id_4dd2bb87_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.accounts_user_user_permissions DROP CONSTRAINT IF EXISTS accounts_user_user_p_user_id_e4f0a161_fk_accounts_;
ALTER TABLE IF EXISTS ONLY public.accounts_user_user_permissions DROP CONSTRAINT IF EXISTS accounts_user_user_p_permission_id_113bb443_fk_auth_perm;
ALTER TABLE IF EXISTS ONLY public.accounts_user_groups DROP CONSTRAINT IF EXISTS accounts_user_groups_user_id_52b62117_fk_accounts_user_id;
ALTER TABLE IF EXISTS ONLY public.accounts_user_groups DROP CONSTRAINT IF EXISTS accounts_user_groups_group_id_bd11a704_fk_auth_group_id;
DROP INDEX IF EXISTS public.profiles_profilestatushistory_profile_id_c571c2e1;
DROP INDEX IF EXISTS public.profiles_profilestatushistory_changed_by_id_661a46f2;
DROP INDEX IF EXISTS public.profiles_profiledocument_uploaded_by_id_f2353aa5;
DROP INDEX IF EXISTS public.profiles_profiledocument_profile_id_ecfa255e;
DROP INDEX IF EXISTS public.profiles_profile_share_token_b2fcbda5_like;
DROP INDEX IF EXISTS public.profiles_profile_created_by_id_13e71bd0;
DROP INDEX IF EXISTS public.profiles_profile_client_id_86bcf235;
DROP INDEX IF EXISTS public.profiles_profile_assigned_to_id_0a9d5d7a;
DROP INDEX IF EXISTS public.profiles_pr_status_2735dc_idx;
DROP INDEX IF EXISTS public.profiles_pr_positio_107f52_idx;
DROP INDEX IF EXISTS public.profiles_pr_created_86c7cf_idx;
DROP INDEX IF EXISTS public.profiles_pr_client__6f8776_idx;
DROP INDEX IF EXISTS public.notifications_notificationtemplate_name_427721ce_like;
DROP INDEX IF EXISTS public.notifications_notificationtemplate_created_by_id_6cc57002;
DROP INDEX IF EXISTS public.notifications_notification_template_id_4027a99c;
DROP INDEX IF EXISTS public.notifications_notification_recipient_id_d055f3f0;
DROP INDEX IF EXISTS public.notifications_notification_content_type_id_74ab3a2c;
DROP INDEX IF EXISTS public.notifications_emaillog_notification_id_38606bb7;
DROP INDEX IF EXISTS public.notificatio_status_c384cf_idx;
DROP INDEX IF EXISTS public.notificatio_status_18a272_idx;
DROP INDEX IF EXISTS public.notificatio_recipie_e285de_idx;
DROP INDEX IF EXISTS public.notificatio_recipie_d274b7_idx;
DROP INDEX IF EXISTS public.notificatio_recipie_564b1f_idx;
DROP INDEX IF EXISTS public.notificatio_name_05069a_idx;
DROP INDEX IF EXISTS public.notificatio_created_eaa7a4_idx;
DROP INDEX IF EXISTS public.notificatio_created_46ad24_idx;
DROP INDEX IF EXISTS public.notificatio_categor_109bef_idx;
DROP INDEX IF EXISTS public.evaluations_templat_f7b15c_idx;
DROP INDEX IF EXISTS public.evaluations_templat_b6e6a5_idx;
DROP INDEX IF EXISTS public.evaluations_status_bf53b0_idx;
DROP INDEX IF EXISTS public.evaluations_evaluationtemplate_share_token_01a8a116_like;
DROP INDEX IF EXISTS public.evaluations_evaluationtemplate_profile_id_25542dbb;
DROP INDEX IF EXISTS public.evaluations_evaluationtemplate_created_by_id_7bb91c05;
DROP INDEX IF EXISTS public.evaluations_evaluationquestion_template_id_657e2982;
DROP INDEX IF EXISTS public.evaluations_evaluationcomment_user_id_dd59b72e;
DROP INDEX IF EXISTS public.evaluations_evaluationcomment_evaluation_id_0f9d5c40;
DROP INDEX IF EXISTS public.evaluations_evaluationanswer_question_id_de33675f;
DROP INDEX IF EXISTS public.evaluations_evaluationanswer_evaluation_id_e69cdf5c;
DROP INDEX IF EXISTS public.evaluations_evaluat_2e5922_idx;
DROP INDEX IF EXISTS public.evaluations_created_383509_idx;
DROP INDEX IF EXISTS public.evaluations_categor_012923_idx;
DROP INDEX IF EXISTS public.evaluations_candidateevaluation_template_id_a5eecbd4;
DROP INDEX IF EXISTS public.evaluations_candidateevaluation_reviewed_by_id_f228a9f2;
DROP INDEX IF EXISTS public.evaluations_candidateevaluation_candidate_id_1240d93f;
DROP INDEX IF EXISTS public.evaluations_candidateevaluation_assigned_by_id_6ba8153a;
DROP INDEX IF EXISTS public.evaluations_candida_919993_idx;
DROP INDEX IF EXISTS public.documents_generateddocument_template_id_2929174a;
DROP INDEX IF EXISTS public.documents_generateddocument_profile_id_8f05cb1a;
DROP INDEX IF EXISTS public.documents_generateddocument_parent_document_id_79b21f36;
DROP INDEX IF EXISTS public.documents_generateddocument_generated_by_id_694e5b24;
DROP INDEX IF EXISTS public.documents_generateddocument_candidate_id_7391b3da;
DROP INDEX IF EXISTS public.documents_g_status_352d42_idx;
DROP INDEX IF EXISTS public.documents_g_profile_ad06b8_idx;
DROP INDEX IF EXISTS public.documents_g_generat_39e0c1_idx;
DROP INDEX IF EXISTS public.documents_g_created_bb89b4_idx;
DROP INDEX IF EXISTS public.documents_g_candida_6e4628_idx;
DROP INDEX IF EXISTS public.documents_documenttemplate_created_by_id_fce09d26;
DROP INDEX IF EXISTS public.documents_documentsharelink_token_8ef3f0fc_like;
DROP INDEX IF EXISTS public.documents_documentsharelink_created_by_id_f55d9d85;
DROP INDEX IF EXISTS public.documents_documentsharelink_candidate_id_1c0f0563;
DROP INDEX IF EXISTS public.documents_documentsection_code_49e643d3_like;
DROP INDEX IF EXISTS public.documents_documentlog_user_id_aab1c269;
DROP INDEX IF EXISTS public.documents_documentlog_document_id_9401ca14;
DROP INDEX IF EXISTS public.documents_d_token_3e71bc_idx;
DROP INDEX IF EXISTS public.documents_d_status_fa41e1_idx;
DROP INDEX IF EXISTS public.documents_d_is_defa_7699cf_idx;
DROP INDEX IF EXISTS public.documents_d_expires_aeb75f_idx;
DROP INDEX IF EXISTS public.documents_d_documen_5f6c2f_idx;
DROP INDEX IF EXISTS public.documents_d_documen_329e75_idx;
DROP INDEX IF EXISTS public.documents_d_created_3285a7_idx;
DROP INDEX IF EXISTS public.documents_d_candida_23f4f8_idx;
DROP INDEX IF EXISTS public.documents_d_action_55adea_idx;
DROP INDEX IF EXISTS public.django_session_session_key_c0390e0f_like;
DROP INDEX IF EXISTS public.django_session_expire_date_a5c62663;
DROP INDEX IF EXISTS public.django_celery_results_taskresult_task_id_de0d95bf_like;
DROP INDEX IF EXISTS public.django_celery_results_groupresult_group_id_a085f1a9_like;
DROP INDEX IF EXISTS public.django_celery_results_chordcounter_group_id_1f70858c_like;
DROP INDEX IF EXISTS public.django_celery_beat_periodictask_solar_id_a87ce72c;
DROP INDEX IF EXISTS public.django_celery_beat_periodictask_name_265a36b7_like;
DROP INDEX IF EXISTS public.django_celery_beat_periodictask_interval_id_a8ca27da;
DROP INDEX IF EXISTS public.django_celery_beat_periodictask_crontab_id_d3cba168;
DROP INDEX IF EXISTS public.django_celery_beat_periodictask_clocked_id_47a69f82;
DROP INDEX IF EXISTS public.django_cele_worker_d54dd8_idx;
DROP INDEX IF EXISTS public.django_cele_task_na_08aec9_idx;
DROP INDEX IF EXISTS public.django_cele_status_9b6201_idx;
DROP INDEX IF EXISTS public.django_cele_date_do_f59aad_idx;
DROP INDEX IF EXISTS public.django_cele_date_do_caae0e_idx;
DROP INDEX IF EXISTS public.django_cele_date_cr_f04a50_idx;
DROP INDEX IF EXISTS public.django_cele_date_cr_bd6c1d_idx;
DROP INDEX IF EXISTS public.django_admin_log_user_id_c564eba6;
DROP INDEX IF EXISTS public.django_admin_log_content_type_id_c4bce8eb;
DROP INDEX IF EXISTS public.clients_sharedlink_created_by_id_064ae660;
DROP INDEX IF EXISTS public.clients_sharedlink_client_id_99160dde;
DROP INDEX IF EXISTS public.clients_contactperson_client_id_202b5343;
DROP INDEX IF EXISTS public.clients_client_rfc_f69145f9_like;
DROP INDEX IF EXISTS public.clients_client_created_by_id_c8f840e4;
DROP INDEX IF EXISTS public.clients_client_assigned_to_id_c92fc76e;
DROP INDEX IF EXISTS public.candidates_candidatestatushistory_changed_by_id_875e918f;
DROP INDEX IF EXISTS public.candidates_candidatestatushistory_candidate_id_674444ad;
DROP INDEX IF EXISTS public.candidates_candidateprofile_profile_id_dced7f64;
DROP INDEX IF EXISTS public.candidates_candidateprofile_candidate_id_f62c56b2;
DROP INDEX IF EXISTS public.candidates_candidatenote_created_by_id_824ee4b7;
DROP INDEX IF EXISTS public.candidates_candidatenote_candidate_id_26e6c7d0;
DROP INDEX IF EXISTS public.candidates_candidatedocument_uploaded_by_id_c1694b33;
DROP INDEX IF EXISTS public.candidates_candidatedocument_candidate_id_6a02b421;
DROP INDEX IF EXISTS public.candidates_candidate_email_47dd07ac_like;
DROP INDEX IF EXISTS public.candidates_candidate_created_by_id_6646b89f;
DROP INDEX IF EXISTS public.candidates_candidate_assigned_to_id_26305a96;
DROP INDEX IF EXISTS public.candidates__status_0f124f_idx;
DROP INDEX IF EXISTS public.candidates__last_na_35ea62_idx;
DROP INDEX IF EXISTS public.candidates__email_188e48_idx;
DROP INDEX IF EXISTS public.candidates__created_d94c2e_idx;
DROP INDEX IF EXISTS public.auth_permission_content_type_id_2f476e4b;
DROP INDEX IF EXISTS public.auth_group_permissions_permission_id_84c5c92e;
DROP INDEX IF EXISTS public.auth_group_permissions_group_id_b120cbf9;
DROP INDEX IF EXISTS public.auth_group_name_a6ea08ec_like;
DROP INDEX IF EXISTS public.ai_services_status_fe84df_idx;
DROP INDEX IF EXISTS public.ai_services_status_b3ba43_idx;
DROP INDEX IF EXISTS public.ai_services_profilegeneration_profile_id_876cd86e;
DROP INDEX IF EXISTS public.ai_services_profilegeneration_created_by_id_7b54ba17;
DROP INDEX IF EXISTS public.ai_services_profile_f20b0e_idx;
DROP INDEX IF EXISTS public.ai_services_profile_dd62e8_idx;
DROP INDEX IF EXISTS public.ai_services_profile_c3e298_idx;
DROP INDEX IF EXISTS public.ai_services_profile_10dc8a_idx;
DROP INDEX IF EXISTS public.ai_services_overall_dd7110_idx;
DROP INDEX IF EXISTS public.ai_services_cvanalysis_created_by_id_825971b2;
DROP INDEX IF EXISTS public.ai_services_cvanalysis_candidate_id_79282286;
DROP INDEX IF EXISTS public.ai_services_created_a9ecdb_idx;
DROP INDEX IF EXISTS public.ai_services_created_7ac9d5_idx;
DROP INDEX IF EXISTS public.ai_services_created_454e36_idx;
DROP INDEX IF EXISTS public.ai_services_created_111ed9_idx;
DROP INDEX IF EXISTS public.ai_services_created_083418_idx;
DROP INDEX IF EXISTS public.ai_services_candidateprofilematching_profile_id_15b8c406;
DROP INDEX IF EXISTS public.ai_services_candidateprofilematching_created_by_id_b20427b1;
DROP INDEX IF EXISTS public.ai_services_candidateprofilematching_candidate_id_0a722bba;
DROP INDEX IF EXISTS public.ai_services_candida_fe2d5c_idx;
DROP INDEX IF EXISTS public.ai_services_candida_e82b5f_idx;
DROP INDEX IF EXISTS public.ai_services_candida_ce5414_idx;
DROP INDEX IF EXISTS public.ai_services_candida_c1ede1_idx;
DROP INDEX IF EXISTS public.ai_services_analysi_9cfb2c_idx;
DROP INDEX IF EXISTS public.ai_services_aiprompttemplate_name_35cfed0f_like;
DROP INDEX IF EXISTS public.ai_services_aiprompttemplate_created_by_id_6bb3bf04;
DROP INDEX IF EXISTS public.ai_services_ailog_profile_id_9ca37259;
DROP INDEX IF EXISTS public.ai_services_ailog_created_by_id_c7a0754b;
DROP INDEX IF EXISTS public.ai_services_ailog_candidate_id_204f0c92;
DROP INDEX IF EXISTS public.ai_services_aiconfiguration_updated_by_id_9d3e232a;
DROP INDEX IF EXISTS public.ai_services_aianalysishistory_profile_id_68304c8a;
DROP INDEX IF EXISTS public.ai_services_aianalysishistory_created_by_id_c8fce608;
DROP INDEX IF EXISTS public.ai_services_aianalysishistory_candidate_id_32114389;
DROP INDEX IF EXISTS public.ai_services_action_163c1d_idx;
DROP INDEX IF EXISTS public.accounts_useractivity_user_id_4dd2bb87;
DROP INDEX IF EXISTS public.accounts_user_user_permissions_user_id_e4f0a161;
DROP INDEX IF EXISTS public.accounts_user_user_permissions_permission_id_113bb443;
DROP INDEX IF EXISTS public.accounts_user_groups_user_id_52b62117;
DROP INDEX IF EXISTS public.accounts_user_groups_group_id_bd11a704;
DROP INDEX IF EXISTS public.accounts_user_email_b2644a56_like;
ALTER TABLE IF EXISTS ONLY public.profiles_profilestatushistory DROP CONSTRAINT IF EXISTS profiles_profilestatushistory_pkey;
ALTER TABLE IF EXISTS ONLY public.profiles_profiledocument DROP CONSTRAINT IF EXISTS profiles_profiledocument_pkey;
ALTER TABLE IF EXISTS ONLY public.profiles_profile DROP CONSTRAINT IF EXISTS profiles_profile_share_token_key;
ALTER TABLE IF EXISTS ONLY public.profiles_profile DROP CONSTRAINT IF EXISTS profiles_profile_pkey;
ALTER TABLE IF EXISTS ONLY public.notifications_notificationtemplate DROP CONSTRAINT IF EXISTS notifications_notificationtemplate_pkey;
ALTER TABLE IF EXISTS ONLY public.notifications_notificationtemplate DROP CONSTRAINT IF EXISTS notifications_notificationtemplate_name_key;
ALTER TABLE IF EXISTS ONLY public.notifications_notificationpreference DROP CONSTRAINT IF EXISTS notifications_notificationpreference_user_id_key;
ALTER TABLE IF EXISTS ONLY public.notifications_notificationpreference DROP CONSTRAINT IF EXISTS notifications_notificationpreference_pkey;
ALTER TABLE IF EXISTS ONLY public.notifications_notification DROP CONSTRAINT IF EXISTS notifications_notification_pkey;
ALTER TABLE IF EXISTS ONLY public.notifications_emaillog DROP CONSTRAINT IF EXISTS notifications_emaillog_pkey;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationtemplate DROP CONSTRAINT IF EXISTS evaluations_evaluationtemplate_share_token_key;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationtemplate DROP CONSTRAINT IF EXISTS evaluations_evaluationtemplate_pkey;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationquestion DROP CONSTRAINT IF EXISTS evaluations_evaluationquestion_pkey;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationcomment DROP CONSTRAINT IF EXISTS evaluations_evaluationcomment_pkey;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationanswer DROP CONSTRAINT IF EXISTS evaluations_evaluationanswer_pkey;
ALTER TABLE IF EXISTS ONLY public.evaluations_evaluationanswer DROP CONSTRAINT IF EXISTS evaluations_evaluationan_evaluation_id_question_i_0ee1f1e2_uniq;
ALTER TABLE IF EXISTS ONLY public.evaluations_candidateevaluation DROP CONSTRAINT IF EXISTS evaluations_candidateevaluation_pkey;
ALTER TABLE IF EXISTS ONLY public.evaluations_candidateevaluation DROP CONSTRAINT IF EXISTS evaluations_candidateeva_candidate_id_template_id_47173607_uniq;
ALTER TABLE IF EXISTS ONLY public.documents_generateddocument DROP CONSTRAINT IF EXISTS documents_generateddocument_pkey;
ALTER TABLE IF EXISTS ONLY public.documents_documenttemplate DROP CONSTRAINT IF EXISTS documents_documenttemplate_pkey;
ALTER TABLE IF EXISTS ONLY public.documents_documentsharelink DROP CONSTRAINT IF EXISTS documents_documentsharelink_token_key;
ALTER TABLE IF EXISTS ONLY public.documents_documentsharelink DROP CONSTRAINT IF EXISTS documents_documentsharelink_pkey;
ALTER TABLE IF EXISTS ONLY public.documents_documentsection DROP CONSTRAINT IF EXISTS documents_documentsection_pkey;
ALTER TABLE IF EXISTS ONLY public.documents_documentsection DROP CONSTRAINT IF EXISTS documents_documentsection_code_key;
ALTER TABLE IF EXISTS ONLY public.documents_documentlog DROP CONSTRAINT IF EXISTS documents_documentlog_pkey;
ALTER TABLE IF EXISTS ONLY public.django_session DROP CONSTRAINT IF EXISTS django_session_pkey;
ALTER TABLE IF EXISTS ONLY public.django_migrations DROP CONSTRAINT IF EXISTS django_migrations_pkey;
ALTER TABLE IF EXISTS ONLY public.django_content_type DROP CONSTRAINT IF EXISTS django_content_type_pkey;
ALTER TABLE IF EXISTS ONLY public.django_content_type DROP CONSTRAINT IF EXISTS django_content_type_app_label_model_76bd3d3b_uniq;
ALTER TABLE IF EXISTS ONLY public.django_celery_results_taskresult DROP CONSTRAINT IF EXISTS django_celery_results_taskresult_task_id_key;
ALTER TABLE IF EXISTS ONLY public.django_celery_results_taskresult DROP CONSTRAINT IF EXISTS django_celery_results_taskresult_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_results_groupresult DROP CONSTRAINT IF EXISTS django_celery_results_groupresult_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_results_groupresult DROP CONSTRAINT IF EXISTS django_celery_results_groupresult_group_id_key;
ALTER TABLE IF EXISTS ONLY public.django_celery_results_chordcounter DROP CONSTRAINT IF EXISTS django_celery_results_chordcounter_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_results_chordcounter DROP CONSTRAINT IF EXISTS django_celery_results_chordcounter_group_id_key;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_solarschedule DROP CONSTRAINT IF EXISTS django_celery_beat_solarschedule_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_solarschedule DROP CONSTRAINT IF EXISTS django_celery_beat_solar_event_latitude_longitude_ba64999a_uniq;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_periodictasks DROP CONSTRAINT IF EXISTS django_celery_beat_periodictasks_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_periodictask DROP CONSTRAINT IF EXISTS django_celery_beat_periodictask_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_periodictask DROP CONSTRAINT IF EXISTS django_celery_beat_periodictask_name_key;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_intervalschedule DROP CONSTRAINT IF EXISTS django_celery_beat_intervalschedule_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_crontabschedule DROP CONSTRAINT IF EXISTS django_celery_beat_crontabschedule_pkey;
ALTER TABLE IF EXISTS ONLY public.django_celery_beat_clockedschedule DROP CONSTRAINT IF EXISTS django_celery_beat_clockedschedule_pkey;
ALTER TABLE IF EXISTS ONLY public.django_admin_log DROP CONSTRAINT IF EXISTS django_admin_log_pkey;
ALTER TABLE IF EXISTS ONLY public.clients_sharedlink DROP CONSTRAINT IF EXISTS clients_sharedlink_token_key;
ALTER TABLE IF EXISTS ONLY public.clients_sharedlink DROP CONSTRAINT IF EXISTS clients_sharedlink_pkey;
ALTER TABLE IF EXISTS ONLY public.clients_contactperson DROP CONSTRAINT IF EXISTS clients_contactperson_pkey;
ALTER TABLE IF EXISTS ONLY public.clients_client DROP CONSTRAINT IF EXISTS clients_client_share_token_key;
ALTER TABLE IF EXISTS ONLY public.clients_client DROP CONSTRAINT IF EXISTS clients_client_rfc_key;
ALTER TABLE IF EXISTS ONLY public.clients_client DROP CONSTRAINT IF EXISTS clients_client_pkey;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatestatushistory DROP CONSTRAINT IF EXISTS candidates_candidatestatushistory_pkey;
ALTER TABLE IF EXISTS ONLY public.candidates_candidateprofile DROP CONSTRAINT IF EXISTS candidates_candidateprofile_pkey;
ALTER TABLE IF EXISTS ONLY public.candidates_candidateprofile DROP CONSTRAINT IF EXISTS candidates_candidateprof_candidate_id_profile_id_c3c8a428_uniq;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatenote DROP CONSTRAINT IF EXISTS candidates_candidatenote_pkey;
ALTER TABLE IF EXISTS ONLY public.candidates_candidatedocument DROP CONSTRAINT IF EXISTS candidates_candidatedocument_pkey;
ALTER TABLE IF EXISTS ONLY public.candidates_candidate DROP CONSTRAINT IF EXISTS candidates_candidate_pkey;
ALTER TABLE IF EXISTS ONLY public.candidates_candidate DROP CONSTRAINT IF EXISTS candidates_candidate_email_key;
ALTER TABLE IF EXISTS ONLY public.auth_permission DROP CONSTRAINT IF EXISTS auth_permission_pkey;
ALTER TABLE IF EXISTS ONLY public.auth_permission DROP CONSTRAINT IF EXISTS auth_permission_content_type_id_codename_01ab375a_uniq;
ALTER TABLE IF EXISTS ONLY public.auth_group DROP CONSTRAINT IF EXISTS auth_group_pkey;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissions_pkey;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissions_group_id_permission_id_0cd325b0_uniq;
ALTER TABLE IF EXISTS ONLY public.auth_group DROP CONSTRAINT IF EXISTS auth_group_name_key;
ALTER TABLE IF EXISTS ONLY public.ai_services_profilegeneration DROP CONSTRAINT IF EXISTS ai_services_profilegeneration_pkey;
ALTER TABLE IF EXISTS ONLY public.ai_services_cvanalysis DROP CONSTRAINT IF EXISTS ai_services_cvanalysis_pkey;
ALTER TABLE IF EXISTS ONLY public.ai_services_candidateprofilematching DROP CONSTRAINT IF EXISTS ai_services_candidateprofilematching_pkey;
ALTER TABLE IF EXISTS ONLY public.ai_services_candidateprofilematching DROP CONSTRAINT IF EXISTS ai_services_candidatepro_candidate_id_profile_id_e686cc1c_uniq;
ALTER TABLE IF EXISTS ONLY public.ai_services_aiprompttemplate DROP CONSTRAINT IF EXISTS ai_services_aiprompttemplate_pkey;
ALTER TABLE IF EXISTS ONLY public.ai_services_aiprompttemplate DROP CONSTRAINT IF EXISTS ai_services_aiprompttemplate_name_key;
ALTER TABLE IF EXISTS ONLY public.ai_services_ailog DROP CONSTRAINT IF EXISTS ai_services_ailog_pkey;
ALTER TABLE IF EXISTS ONLY public.ai_services_aiconfiguration DROP CONSTRAINT IF EXISTS ai_services_aiconfiguration_pkey;
ALTER TABLE IF EXISTS ONLY public.ai_services_aianalysishistory DROP CONSTRAINT IF EXISTS ai_services_aianalysishistory_pkey;
ALTER TABLE IF EXISTS ONLY public.accounts_useractivity DROP CONSTRAINT IF EXISTS accounts_useractivity_pkey;
ALTER TABLE IF EXISTS ONLY public.accounts_user_user_permissions DROP CONSTRAINT IF EXISTS accounts_user_user_permissions_pkey;
ALTER TABLE IF EXISTS ONLY public.accounts_user_user_permissions DROP CONSTRAINT IF EXISTS accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq;
ALTER TABLE IF EXISTS ONLY public.accounts_user DROP CONSTRAINT IF EXISTS accounts_user_pkey;
ALTER TABLE IF EXISTS ONLY public.accounts_user_groups DROP CONSTRAINT IF EXISTS accounts_user_groups_user_id_group_id_59c0b32f_uniq;
ALTER TABLE IF EXISTS ONLY public.accounts_user_groups DROP CONSTRAINT IF EXISTS accounts_user_groups_pkey;
ALTER TABLE IF EXISTS ONLY public.accounts_user DROP CONSTRAINT IF EXISTS accounts_user_email_key;
DROP TABLE IF EXISTS public.profiles_profilestatushistory;
DROP TABLE IF EXISTS public.profiles_profiledocument;
DROP TABLE IF EXISTS public.profiles_profile;
DROP TABLE IF EXISTS public.notifications_notificationtemplate;
DROP TABLE IF EXISTS public.notifications_notificationpreference;
DROP TABLE IF EXISTS public.notifications_notification;
DROP TABLE IF EXISTS public.notifications_emaillog;
DROP TABLE IF EXISTS public.evaluations_evaluationtemplate;
DROP TABLE IF EXISTS public.evaluations_evaluationquestion;
DROP TABLE IF EXISTS public.evaluations_evaluationcomment;
DROP TABLE IF EXISTS public.evaluations_evaluationanswer;
DROP TABLE IF EXISTS public.evaluations_candidateevaluation;
DROP TABLE IF EXISTS public.documents_generateddocument;
DROP TABLE IF EXISTS public.documents_documenttemplate;
DROP TABLE IF EXISTS public.documents_documentsharelink;
DROP TABLE IF EXISTS public.documents_documentsection;
DROP TABLE IF EXISTS public.documents_documentlog;
DROP TABLE IF EXISTS public.django_session;
DROP TABLE IF EXISTS public.django_migrations;
DROP TABLE IF EXISTS public.django_content_type;
DROP TABLE IF EXISTS public.django_celery_results_taskresult;
DROP TABLE IF EXISTS public.django_celery_results_groupresult;
DROP TABLE IF EXISTS public.django_celery_results_chordcounter;
DROP TABLE IF EXISTS public.django_celery_beat_solarschedule;
DROP TABLE IF EXISTS public.django_celery_beat_periodictasks;
DROP TABLE IF EXISTS public.django_celery_beat_periodictask;
DROP TABLE IF EXISTS public.django_celery_beat_intervalschedule;
DROP TABLE IF EXISTS public.django_celery_beat_crontabschedule;
DROP TABLE IF EXISTS public.django_celery_beat_clockedschedule;
DROP TABLE IF EXISTS public.django_admin_log;
DROP TABLE IF EXISTS public.clients_sharedlink;
DROP TABLE IF EXISTS public.clients_contactperson;
DROP TABLE IF EXISTS public.clients_client;
DROP TABLE IF EXISTS public.candidates_candidatestatushistory;
DROP TABLE IF EXISTS public.candidates_candidateprofile;
DROP TABLE IF EXISTS public.candidates_candidatenote;
DROP TABLE IF EXISTS public.candidates_candidatedocument;
DROP TABLE IF EXISTS public.candidates_candidate;
DROP TABLE IF EXISTS public.auth_permission;
DROP TABLE IF EXISTS public.auth_group_permissions;
DROP TABLE IF EXISTS public.auth_group;
DROP TABLE IF EXISTS public.ai_services_profilegeneration;
DROP TABLE IF EXISTS public.ai_services_cvanalysis;
DROP TABLE IF EXISTS public.ai_services_candidateprofilematching;
DROP TABLE IF EXISTS public.ai_services_aiprompttemplate;
DROP TABLE IF EXISTS public.ai_services_ailog;
DROP TABLE IF EXISTS public.ai_services_aiconfiguration;
DROP TABLE IF EXISTS public.ai_services_aianalysishistory;
DROP TABLE IF EXISTS public.accounts_useractivity;
DROP TABLE IF EXISTS public.accounts_user_user_permissions;
DROP TABLE IF EXISTS public.accounts_user_groups;
DROP TABLE IF EXISTS public.accounts_user;
SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: accounts_user; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.accounts_user (
    id bigint NOT NULL,
    password character varying(128) NOT NULL,
    last_login timestamp with time zone,
    is_superuser boolean NOT NULL,
    first_name character varying(150) NOT NULL,
    last_name character varying(150) NOT NULL,
    is_staff boolean NOT NULL,
    date_joined timestamp with time zone NOT NULL,
    email character varying(254) NOT NULL,
    role character varying(20) NOT NULL,
    phone character varying(20),
    avatar character varying(100),
    is_active boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


--
-- Name: accounts_user_groups; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.accounts_user_groups (
    id bigint NOT NULL,
    user_id bigint NOT NULL,
    group_id integer NOT NULL
);


--
-- Name: accounts_user_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.accounts_user_groups ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.accounts_user_groups_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: accounts_user_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.accounts_user ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.accounts_user_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: accounts_user_user_permissions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.accounts_user_user_permissions (
    id bigint NOT NULL,
    user_id bigint NOT NULL,
    permission_id integer NOT NULL
);


--
-- Name: accounts_user_user_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.accounts_user_user_permissions ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.accounts_user_user_permissions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: accounts_useractivity; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.accounts_useractivity (
    id bigint NOT NULL,
    action character varying(100) NOT NULL,
    description text NOT NULL,
    ip_address inet,
    "timestamp" timestamp with time zone NOT NULL,
    user_id bigint NOT NULL
);


--
-- Name: accounts_useractivity_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.accounts_useractivity ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.accounts_useractivity_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ai_services_aianalysishistory; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_services_aianalysishistory (
    id bigint NOT NULL,
    analysis_type character varying(50) NOT NULL,
    input_data jsonb NOT NULL,
    output_data jsonb NOT NULL,
    tokens_used integer NOT NULL,
    processing_time double precision NOT NULL,
    model_used character varying(100) NOT NULL,
    success boolean NOT NULL,
    error_message text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    candidate_id bigint,
    created_by_id bigint,
    profile_id bigint
);


--
-- Name: ai_services_aianalysishistory_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ai_services_aianalysishistory ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ai_services_aianalysishistory_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ai_services_aiconfiguration; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_services_aiconfiguration (
    id bigint NOT NULL,
    api_key_encrypted text NOT NULL,
    default_model character varying(100) NOT NULL,
    max_tokens_per_request integer NOT NULL,
    daily_token_limit integer NOT NULL,
    tokens_used_today integer NOT NULL,
    last_reset_date date NOT NULL,
    auto_analyze_cvs boolean NOT NULL,
    auto_generate_profiles boolean NOT NULL,
    auto_match_candidates boolean NOT NULL,
    enable_async_processing boolean NOT NULL,
    retry_on_failure boolean NOT NULL,
    max_retries integer NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    updated_by_id bigint
);


--
-- Name: ai_services_aiconfiguration_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ai_services_aiconfiguration ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ai_services_aiconfiguration_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ai_services_ailog; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_services_ailog (
    id bigint NOT NULL,
    action character varying(50) NOT NULL,
    prompt text NOT NULL,
    response text NOT NULL,
    model_used character varying(100) NOT NULL,
    tokens_input integer NOT NULL,
    tokens_output integer NOT NULL,
    execution_time double precision NOT NULL,
    success boolean NOT NULL,
    error_message text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    candidate_id bigint,
    created_by_id bigint,
    profile_id bigint
);


--
-- Name: ai_services_ailog_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ai_services_ailog ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ai_services_ailog_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ai_services_aiprompttemplate; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_services_aiprompttemplate (
    id bigint NOT NULL,
    name character varying(100) NOT NULL,
    analysis_type character varying(50) NOT NULL,
    prompt_template text NOT NULL,
    system_message text NOT NULL,
    is_active boolean NOT NULL,
    description text NOT NULL,
    max_tokens integer NOT NULL,
    temperature double precision NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    created_by_id bigint
);


--
-- Name: ai_services_aiprompttemplate_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ai_services_aiprompttemplate ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ai_services_aiprompttemplate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ai_services_candidateprofilematching; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_services_candidateprofilematching (
    id bigint NOT NULL,
    overall_score integer NOT NULL,
    technical_skills_score integer NOT NULL,
    soft_skills_score integer NOT NULL,
    experience_score integer NOT NULL,
    education_score integer NOT NULL,
    location_score integer NOT NULL,
    salary_score integer NOT NULL,
    matching_analysis text NOT NULL,
    strengths jsonb NOT NULL,
    gaps jsonb NOT NULL,
    recommendations text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    candidate_id bigint NOT NULL,
    created_by_id bigint,
    profile_id bigint NOT NULL
);


--
-- Name: ai_services_candidateprofilematching_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ai_services_candidateprofilematching ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ai_services_candidateprofilematching_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ai_services_cvanalysis; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_services_cvanalysis (
    id bigint NOT NULL,
    document_file character varying(100) NOT NULL,
    extracted_text text NOT NULL,
    parsed_data jsonb NOT NULL,
    ai_summary text NOT NULL,
    strengths jsonb NOT NULL,
    weaknesses jsonb NOT NULL,
    recommended_positions jsonb NOT NULL,
    status character varying(20) NOT NULL,
    error_message text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    completed_at timestamp with time zone,
    processing_time double precision NOT NULL,
    candidate_id bigint NOT NULL,
    created_by_id bigint
);


--
-- Name: ai_services_cvanalysis_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ai_services_cvanalysis ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ai_services_cvanalysis_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ai_services_profilegeneration; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_services_profilegeneration (
    id bigint NOT NULL,
    meeting_transcription text NOT NULL,
    additional_notes text NOT NULL,
    generated_profile_data jsonb NOT NULL,
    status character varying(20) NOT NULL,
    error_message text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    completed_at timestamp with time zone,
    processing_time double precision NOT NULL,
    created_by_id bigint,
    profile_id bigint
);


--
-- Name: ai_services_profilegeneration_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ai_services_profilegeneration ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ai_services_profilegeneration_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: auth_group; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_group (
    id integer NOT NULL,
    name character varying(150) NOT NULL
);


--
-- Name: auth_group_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.auth_group ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_group_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: auth_group_permissions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_group_permissions (
    id bigint NOT NULL,
    group_id integer NOT NULL,
    permission_id integer NOT NULL
);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.auth_group_permissions ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_group_permissions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: auth_permission; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_permission (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    content_type_id integer NOT NULL,
    codename character varying(100) NOT NULL
);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.auth_permission ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_permission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: candidates_candidate; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.candidates_candidate (
    id bigint NOT NULL,
    first_name character varying(100) NOT NULL,
    last_name character varying(100) NOT NULL,
    email character varying(254) NOT NULL,
    phone character varying(20) NOT NULL,
    alternative_phone character varying(20) NOT NULL,
    city character varying(100) NOT NULL,
    state character varying(100) NOT NULL,
    country character varying(100) NOT NULL,
    address text NOT NULL,
    current_position character varying(200) NOT NULL,
    current_company character varying(200) NOT NULL,
    years_of_experience integer NOT NULL,
    education_level character varying(100) NOT NULL,
    university character varying(200) NOT NULL,
    degree character varying(200) NOT NULL,
    skills jsonb NOT NULL,
    languages jsonb NOT NULL,
    certifications jsonb NOT NULL,
    salary_expectation_min numeric(10,2),
    salary_expectation_max numeric(10,2),
    salary_currency character varying(3) NOT NULL,
    status character varying(20) NOT NULL,
    source character varying(100) NOT NULL,
    ai_summary text NOT NULL,
    ai_match_score integer,
    ai_analysis jsonb NOT NULL,
    internal_notes text NOT NULL,
    available_from date,
    notice_period_days integer,
    linkedin_url character varying(200) NOT NULL,
    portfolio_url character varying(200) NOT NULL,
    github_url character varying(200) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    assigned_to_id bigint,
    created_by_id bigint
);


--
-- Name: candidates_candidate_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.candidates_candidate ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.candidates_candidate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: candidates_candidatedocument; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.candidates_candidatedocument (
    id bigint NOT NULL,
    document_type character varying(50) NOT NULL,
    file character varying(100) NOT NULL,
    original_filename character varying(255) NOT NULL,
    description character varying(200) NOT NULL,
    ai_extracted_text text NOT NULL,
    ai_parsed_data jsonb NOT NULL,
    uploaded_at timestamp with time zone NOT NULL,
    candidate_id bigint NOT NULL,
    uploaded_by_id bigint
);


--
-- Name: candidates_candidatedocument_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.candidates_candidatedocument ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.candidates_candidatedocument_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: candidates_candidatenote; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.candidates_candidatenote (
    id bigint NOT NULL,
    note text NOT NULL,
    is_important boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    candidate_id bigint NOT NULL,
    created_by_id bigint
);


--
-- Name: candidates_candidatenote_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.candidates_candidatenote ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.candidates_candidatenote_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: candidates_candidateprofile; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.candidates_candidateprofile (
    id bigint NOT NULL,
    status character varying(30) NOT NULL,
    match_percentage integer,
    overall_rating numeric(3,2),
    notes text NOT NULL,
    rejection_reason text NOT NULL,
    applied_at timestamp with time zone NOT NULL,
    interview_date timestamp with time zone,
    offer_date timestamp with time zone,
    candidate_id bigint NOT NULL,
    profile_id bigint NOT NULL
);


--
-- Name: candidates_candidateprofile_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.candidates_candidateprofile ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.candidates_candidateprofile_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: candidates_candidatestatushistory; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.candidates_candidatestatushistory (
    id bigint NOT NULL,
    from_status character varying(20) NOT NULL,
    to_status character varying(20) NOT NULL,
    notes text NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    candidate_id bigint NOT NULL,
    changed_by_id bigint
);


--
-- Name: candidates_candidatestatushistory_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.candidates_candidatestatushistory ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.candidates_candidatestatushistory_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: clients_client; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.clients_client (
    id bigint NOT NULL,
    company_name character varying(200) NOT NULL,
    rfc character varying(13) NOT NULL,
    industry character varying(100) NOT NULL,
    website character varying(200),
    contact_name character varying(200) NOT NULL,
    contact_email character varying(254) NOT NULL,
    contact_phone character varying(20) NOT NULL,
    contact_position character varying(100) NOT NULL,
    address_street character varying(200) NOT NULL,
    address_city character varying(100) NOT NULL,
    address_state character varying(100) NOT NULL,
    address_zip character varying(10) NOT NULL,
    address_country character varying(100) NOT NULL,
    is_active boolean NOT NULL,
    notes text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    assigned_to_id bigint,
    created_by_id bigint,
    share_token uuid,
    share_token_expires_at timestamp with time zone,
    share_token_created_at timestamp with time zone
);


--
-- Name: clients_client_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.clients_client ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.clients_client_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: clients_contactperson; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.clients_contactperson (
    id bigint NOT NULL,
    name character varying(200) NOT NULL,
    "position" character varying(100) NOT NULL,
    email character varying(254) NOT NULL,
    phone character varying(20) NOT NULL,
    is_primary boolean NOT NULL,
    notes text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    client_id bigint NOT NULL
);


--
-- Name: clients_contactperson_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.clients_contactperson ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.clients_contactperson_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: clients_sharedlink; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.clients_sharedlink (
    id bigint NOT NULL,
    token uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    expires_at timestamp with time zone,
    duration_hours integer NOT NULL,
    used_at timestamp with time zone,
    status character varying(20) NOT NULL,
    created_by_id bigint,
    client_id bigint NOT NULL
);


--
-- Name: clients_sharedlink_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.clients_sharedlink ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.clients_sharedlink_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_admin_log; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_admin_log (
    id integer NOT NULL,
    action_time timestamp with time zone NOT NULL,
    object_id text,
    object_repr character varying(200) NOT NULL,
    action_flag smallint NOT NULL,
    change_message text NOT NULL,
    content_type_id integer,
    user_id bigint NOT NULL,
    CONSTRAINT django_admin_log_action_flag_check CHECK ((action_flag >= 0))
);


--
-- Name: django_admin_log_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_admin_log ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_admin_log_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_clockedschedule; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_beat_clockedschedule (
    id integer NOT NULL,
    clocked_time timestamp with time zone NOT NULL
);


--
-- Name: django_celery_beat_clockedschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_beat_clockedschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_clockedschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_crontabschedule; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_beat_crontabschedule (
    id integer NOT NULL,
    minute character varying(240) NOT NULL,
    hour character varying(96) NOT NULL,
    day_of_week character varying(64) NOT NULL,
    day_of_month character varying(124) NOT NULL,
    month_of_year character varying(64) NOT NULL,
    timezone character varying(63) NOT NULL
);


--
-- Name: django_celery_beat_crontabschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_beat_crontabschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_crontabschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_intervalschedule; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_beat_intervalschedule (
    id integer NOT NULL,
    every integer NOT NULL,
    period character varying(24) NOT NULL
);


--
-- Name: django_celery_beat_intervalschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_beat_intervalschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_intervalschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_periodictask; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_beat_periodictask (
    id integer NOT NULL,
    name character varying(200) NOT NULL,
    task character varying(200) NOT NULL,
    args text NOT NULL,
    kwargs text NOT NULL,
    queue character varying(200),
    exchange character varying(200),
    routing_key character varying(200),
    expires timestamp with time zone,
    enabled boolean NOT NULL,
    last_run_at timestamp with time zone,
    total_run_count integer NOT NULL,
    date_changed timestamp with time zone NOT NULL,
    description text NOT NULL,
    crontab_id integer,
    interval_id integer,
    solar_id integer,
    one_off boolean NOT NULL,
    start_time timestamp with time zone,
    priority integer,
    headers text NOT NULL,
    clocked_id integer,
    expire_seconds integer,
    CONSTRAINT django_celery_beat_periodictask_expire_seconds_check CHECK ((expire_seconds >= 0)),
    CONSTRAINT django_celery_beat_periodictask_priority_check CHECK ((priority >= 0)),
    CONSTRAINT django_celery_beat_periodictask_total_run_count_check CHECK ((total_run_count >= 0))
);


--
-- Name: django_celery_beat_periodictask_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_beat_periodictask ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_periodictask_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_periodictasks; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_beat_periodictasks (
    ident smallint NOT NULL,
    last_update timestamp with time zone NOT NULL
);


--
-- Name: django_celery_beat_solarschedule; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_beat_solarschedule (
    id integer NOT NULL,
    event character varying(24) NOT NULL,
    latitude numeric(9,6) NOT NULL,
    longitude numeric(9,6) NOT NULL
);


--
-- Name: django_celery_beat_solarschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_beat_solarschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_solarschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_results_chordcounter; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_results_chordcounter (
    id integer NOT NULL,
    group_id character varying(255) NOT NULL,
    sub_tasks text NOT NULL,
    count integer NOT NULL,
    CONSTRAINT django_celery_results_chordcounter_count_check CHECK ((count >= 0))
);


--
-- Name: django_celery_results_chordcounter_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_results_chordcounter ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_results_chordcounter_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_results_groupresult; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_results_groupresult (
    id integer NOT NULL,
    group_id character varying(255) NOT NULL,
    date_created timestamp with time zone NOT NULL,
    date_done timestamp with time zone NOT NULL,
    content_type character varying(128) NOT NULL,
    content_encoding character varying(64) NOT NULL,
    result text
);


--
-- Name: django_celery_results_groupresult_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_results_groupresult ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_results_groupresult_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_results_taskresult; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_celery_results_taskresult (
    id integer NOT NULL,
    task_id character varying(255) NOT NULL,
    status character varying(50) NOT NULL,
    content_type character varying(128) NOT NULL,
    content_encoding character varying(64) NOT NULL,
    result text,
    date_done timestamp with time zone NOT NULL,
    traceback text,
    meta text,
    task_args text,
    task_kwargs text,
    task_name character varying(255),
    worker character varying(100),
    date_created timestamp with time zone NOT NULL,
    periodic_task_name character varying(255)
);


--
-- Name: django_celery_results_taskresult_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_celery_results_taskresult ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_results_taskresult_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_content_type; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_content_type (
    id integer NOT NULL,
    app_label character varying(100) NOT NULL,
    model character varying(100) NOT NULL
);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_content_type ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_content_type_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_migrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_migrations (
    id bigint NOT NULL,
    app character varying(255) NOT NULL,
    name character varying(255) NOT NULL,
    applied timestamp with time zone NOT NULL
);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_migrations ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_migrations_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_session; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_session (
    session_key character varying(40) NOT NULL,
    session_data text NOT NULL,
    expire_date timestamp with time zone NOT NULL
);


--
-- Name: documents_documentlog; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.documents_documentlog (
    id bigint NOT NULL,
    action character varying(20) NOT NULL,
    details jsonb NOT NULL,
    ip_address inet,
    created_at timestamp with time zone NOT NULL,
    user_id bigint,
    document_id bigint NOT NULL
);


--
-- Name: documents_documentlog_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.documents_documentlog ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.documents_documentlog_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: documents_documentsection; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.documents_documentsection (
    id bigint NOT NULL,
    name character varying(200) NOT NULL,
    code character varying(100) NOT NULL,
    description text NOT NULL,
    content text NOT NULL,
    "order" integer NOT NULL,
    is_active boolean NOT NULL,
    available_variables jsonb NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


--
-- Name: documents_documentsection_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.documents_documentsection ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.documents_documentsection_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: documents_documentsharelink; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.documents_documentsharelink (
    id bigint NOT NULL,
    token character varying(64) NOT NULL,
    requested_document_types jsonb NOT NULL,
    uploaded_documents jsonb NOT NULL,
    status character varying(20) NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    message text NOT NULL,
    config jsonb NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    access_count integer NOT NULL,
    last_accessed_at timestamp with time zone,
    completed_at timestamp with time zone,
    candidate_id bigint NOT NULL,
    created_by_id bigint
);


--
-- Name: documents_documentsharelink_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.documents_documentsharelink ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.documents_documentsharelink_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: documents_documenttemplate; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.documents_documenttemplate (
    id bigint NOT NULL,
    name character varying(200) NOT NULL,
    description text NOT NULL,
    document_type character varying(50) NOT NULL,
    header_text character varying(200) NOT NULL,
    footer_text character varying(200) NOT NULL,
    logo character varying(100),
    style_config jsonb NOT NULL,
    sections jsonb NOT NULL,
    is_active boolean NOT NULL,
    is_default boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    created_by_id bigint
);


--
-- Name: documents_documenttemplate_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.documents_documenttemplate ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.documents_documenttemplate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: documents_generateddocument; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.documents_generateddocument (
    id bigint NOT NULL,
    title character varying(200) NOT NULL,
    description text NOT NULL,
    custom_data jsonb NOT NULL,
    file character varying(100),
    file_size integer NOT NULL,
    status character varying(20) NOT NULL,
    error_message text NOT NULL,
    generation_time double precision NOT NULL,
    download_count integer NOT NULL,
    last_downloaded_at timestamp with time zone,
    version integer NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    candidate_id bigint,
    generated_by_id bigint,
    parent_document_id bigint,
    profile_id bigint,
    template_id bigint
);


--
-- Name: documents_generateddocument_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.documents_generateddocument ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.documents_generateddocument_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: evaluations_candidateevaluation; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.evaluations_candidateevaluation (
    id bigint NOT NULL,
    status character varying(20) NOT NULL,
    assigned_at timestamp with time zone NOT NULL,
    started_at timestamp with time zone,
    completed_at timestamp with time zone,
    reviewed_at timestamp with time zone,
    expires_at timestamp with time zone,
    auto_score numeric(5,2),
    manual_score numeric(5,2),
    final_score numeric(5,2),
    passed boolean,
    evaluator_comments text NOT NULL,
    internal_notes text NOT NULL,
    time_taken_minutes integer,
    assigned_by_id bigint,
    candidate_id bigint NOT NULL,
    reviewed_by_id bigint,
    template_id bigint NOT NULL,
    CONSTRAINT evaluations_candidateevaluation_time_taken_minutes_check CHECK ((time_taken_minutes >= 0))
);


--
-- Name: evaluations_candidateevaluation_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.evaluations_candidateevaluation ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.evaluations_candidateevaluation_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: evaluations_evaluationanswer; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.evaluations_evaluationanswer (
    id bigint NOT NULL,
    answer_text text NOT NULL,
    selected_option character varying(500) NOT NULL,
    scale_value integer,
    file_upload character varying(100),
    is_correct boolean,
    points_earned numeric(5,2),
    feedback text NOT NULL,
    answered_at timestamp with time zone NOT NULL,
    evaluation_id bigint NOT NULL,
    question_id bigint NOT NULL,
    CONSTRAINT evaluations_evaluationanswer_scale_value_check CHECK ((scale_value >= 0))
);


--
-- Name: evaluations_evaluationanswer_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.evaluations_evaluationanswer ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.evaluations_evaluationanswer_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: evaluations_evaluationcomment; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.evaluations_evaluationcomment (
    id bigint NOT NULL,
    comment text NOT NULL,
    is_internal boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    evaluation_id bigint NOT NULL,
    user_id bigint
);


--
-- Name: evaluations_evaluationcomment_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.evaluations_evaluationcomment ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.evaluations_evaluationcomment_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: evaluations_evaluationquestion; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.evaluations_evaluationquestion (
    id bigint NOT NULL,
    question_text text NOT NULL,
    question_type character varying(20) NOT NULL,
    options jsonb NOT NULL,
    correct_answer jsonb,
    points numeric(5,2) NOT NULL,
    is_required boolean NOT NULL,
    "order" integer NOT NULL,
    help_text text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    template_id bigint NOT NULL,
    CONSTRAINT evaluations_evaluationquestion_order_check CHECK (("order" >= 0))
);


--
-- Name: evaluations_evaluationquestion_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.evaluations_evaluationquestion ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.evaluations_evaluationquestion_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: evaluations_evaluationtemplate; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.evaluations_evaluationtemplate (
    id bigint NOT NULL,
    title character varying(200) NOT NULL,
    description text NOT NULL,
    category character varying(20) NOT NULL,
    duration_minutes integer NOT NULL,
    passing_score numeric(5,2) NOT NULL,
    is_active boolean NOT NULL,
    is_template boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    created_by_id bigint,
    profile_id bigint,
    share_token character varying(255),
    CONSTRAINT evaluations_evaluationtemplate_duration_minutes_check CHECK ((duration_minutes >= 0))
);


--
-- Name: evaluations_evaluationtemplate_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.evaluations_evaluationtemplate ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.evaluations_evaluationtemplate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: notifications_emaillog; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications_emaillog (
    id bigint NOT NULL,
    recipient character varying(254) NOT NULL,
    subject character varying(255) NOT NULL,
    body_text text NOT NULL,
    body_html text NOT NULL,
    status character varying(10) NOT NULL,
    sent_at timestamp with time zone,
    error_message text NOT NULL,
    opened_at timestamp with time zone,
    clicked_at timestamp with time zone,
    created_at timestamp with time zone NOT NULL,
    headers jsonb NOT NULL,
    attachments jsonb NOT NULL,
    notification_id bigint
);


--
-- Name: notifications_emaillog_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.notifications_emaillog ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.notifications_emaillog_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: notifications_notification; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications_notification (
    id bigint NOT NULL,
    title character varying(255) NOT NULL,
    message text NOT NULL,
    email_subject character varying(255) NOT NULL,
    email_body text NOT NULL,
    status character varying(10) NOT NULL,
    notification_type character varying(10) NOT NULL,
    priority character varying(10) NOT NULL,
    object_id integer,
    context_data jsonb NOT NULL,
    created_at timestamp with time zone NOT NULL,
    sent_at timestamp with time zone,
    read_at timestamp with time zone,
    expires_at timestamp with time zone,
    email_sent boolean NOT NULL,
    email_error text NOT NULL,
    action_url character varying(200) NOT NULL,
    content_type_id integer,
    recipient_id bigint NOT NULL,
    template_id bigint,
    CONSTRAINT notifications_notification_object_id_check CHECK ((object_id >= 0))
);


--
-- Name: notifications_notification_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.notifications_notification ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.notifications_notification_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: notifications_notificationpreference; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications_notificationpreference (
    id bigint NOT NULL,
    email_notifications_enabled boolean NOT NULL,
    in_app_notifications_enabled boolean NOT NULL,
    notify_evaluations boolean NOT NULL,
    notify_candidates boolean NOT NULL,
    notify_profiles boolean NOT NULL,
    notify_system boolean NOT NULL,
    notify_reminders boolean NOT NULL,
    notify_alerts boolean NOT NULL,
    digest_enabled boolean NOT NULL,
    digest_time time without time zone,
    sound_enabled boolean NOT NULL,
    desktop_notifications boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    user_id bigint NOT NULL
);


--
-- Name: notifications_notificationpreference_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.notifications_notificationpreference ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.notifications_notificationpreference_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: notifications_notificationtemplate; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.notifications_notificationtemplate (
    id bigint NOT NULL,
    name character varying(200) NOT NULL,
    title character varying(255) NOT NULL,
    description text NOT NULL,
    category character varying(20) NOT NULL,
    notification_type character varying(10) NOT NULL,
    email_subject character varying(255) NOT NULL,
    email_body_html text NOT NULL,
    email_body_text text NOT NULL,
    in_app_title character varying(255) NOT NULL,
    in_app_message text NOT NULL,
    is_active boolean NOT NULL,
    priority character varying(10) NOT NULL,
    available_variables jsonb NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    created_by_id bigint
);


--
-- Name: notifications_notificationtemplate_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.notifications_notificationtemplate ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.notifications_notificationtemplate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: profiles_profile; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.profiles_profile (
    id bigint NOT NULL,
    position_title character varying(200) NOT NULL,
    position_description text NOT NULL,
    department character varying(100) NOT NULL,
    location_city character varying(100) NOT NULL,
    location_state character varying(100) NOT NULL,
    is_remote boolean NOT NULL,
    is_hybrid boolean NOT NULL,
    salary_min numeric(10,2) NOT NULL,
    salary_max numeric(10,2) NOT NULL,
    salary_currency character varying(3) NOT NULL,
    salary_period character varying(20) NOT NULL,
    education_level character varying(100) NOT NULL,
    years_experience integer NOT NULL,
    age_min integer,
    age_max integer,
    technical_skills jsonb NOT NULL,
    soft_skills jsonb NOT NULL,
    languages jsonb NOT NULL,
    benefits text NOT NULL,
    additional_requirements text NOT NULL,
    status character varying(30) NOT NULL,
    service_type character varying(20) NOT NULL,
    number_of_positions integer NOT NULL,
    priority character varying(20) NOT NULL,
    desired_start_date date,
    deadline date,
    meeting_transcription text NOT NULL,
    internal_notes text NOT NULL,
    client_approved boolean NOT NULL,
    client_approval_date timestamp with time zone,
    client_feedback text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    completed_at timestamp with time zone,
    assigned_to_id bigint,
    client_id bigint NOT NULL,
    created_by_id bigint,
    published_platforms jsonb NOT NULL,
    share_token character varying(255),
    share_token_expires_at timestamp with time zone
);


--
-- Name: profiles_profile_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.profiles_profile ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.profiles_profile_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: profiles_profiledocument; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.profiles_profiledocument (
    id bigint NOT NULL,
    document_type character varying(50) NOT NULL,
    file character varying(100) NOT NULL,
    description character varying(200) NOT NULL,
    uploaded_at timestamp with time zone NOT NULL,
    profile_id bigint NOT NULL,
    uploaded_by_id bigint,
    published_platforms jsonb NOT NULL
);


--
-- Name: profiles_profiledocument_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.profiles_profiledocument ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.profiles_profiledocument_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: profiles_profilestatushistory; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.profiles_profilestatushistory (
    id bigint NOT NULL,
    from_status character varying(30) NOT NULL,
    to_status character varying(30) NOT NULL,
    notes text NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    changed_by_id bigint,
    profile_id bigint NOT NULL
);


--
-- Name: profiles_profilestatushistory_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.profiles_profilestatushistory ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.profiles_profilestatushistory_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Data for Name: accounts_user; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.accounts_user (id, password, last_login, is_superuser, first_name, last_name, is_staff, date_joined, email, role, phone, avatar, is_active, created_at, updated_at) FROM stdin;
1	pbkdf2_sha256$720000$i6DjSslqx581RM7AnVeTzk$pRdnDgYXK7pDH0lUE9Bu18MLYLhn3Ej1UgzJAabX71U=	2026-02-09 14:38:11.149274+00	t	Eduardo	Pedroza	t	2025-11-04 17:55:53.258764+00	jpedroza.bechapra@gmail.com	admin	\N		t	2025-11-04 17:55:53.709821+00	2026-02-09 14:42:38.295375+00
9	pbkdf2_sha256$720000$p23jjJqXIwGO9Q3f2qKlRT$A+Mk6Ksgl3MB18eloQs/Zb79AtymsMOV82A2XDcMj1I=	2026-02-10 19:58:30.883048+00	t	Admin	Bausen	t	2026-02-09 14:42:38.337009+00	admin@bausen.com	admin	\N		t	2026-02-09 14:42:38.338067+00	2026-02-10 19:58:23.155854+00
7	pbkdf2_sha256$720000$EmAZR6207jfwRiKjeEW4V6$pEQ8b5/ZXDNKHIyjvN/Jx4BUAXOlOx5gBM+0v7yWWq8=	2026-02-11 16:52:05.625153+00	f	Director	Bechapra	f	2025-11-19 16:29:16.312565+00	director@bausen.com	director	\N		t	2025-11-19 16:29:16.83859+00	2026-02-09 14:41:59.135872+00
8	pbkdf2_sha256$720000$TcEPMLGJYVxD08JYRNSC6T$6daMyTRVLvf3sDFbxzREFbpyPmixFb0Dm6WrjpT76XQ=	2026-02-11 17:38:12.25302+00	f	Supervisor	Bausen	f	2026-02-09 14:41:59.512601+00	supervisor@bausen.com	supervisor	\N		t	2026-02-09 14:41:59.513104+00	2026-02-09 17:56:11.743132+00
\.


--
-- Data for Name: accounts_user_groups; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.accounts_user_groups (id, user_id, group_id) FROM stdin;
\.


--
-- Data for Name: accounts_user_user_permissions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.accounts_user_user_permissions (id, user_id, permission_id) FROM stdin;
\.


--
-- Data for Name: accounts_useractivity; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.accounts_useractivity (id, action, description, ip_address, "timestamp", user_id) FROM stdin;
1	delete_user	Desactivó el usuario supervisor@bausen.com	172.18.0.1	2026-02-09 17:55:06.591791+00	9
2	update_user	Actualizó el usuario supervisor@bausen.com	172.18.0.1	2026-02-09 17:56:11.748728+00	9
\.


--
-- Data for Name: ai_services_aianalysishistory; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_services_aianalysishistory (id, analysis_type, input_data, output_data, tokens_used, processing_time, model_used, success, error_message, created_at, candidate_id, created_by_id, profile_id) FROM stdin;
\.


--
-- Data for Name: ai_services_aiconfiguration; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_services_aiconfiguration (id, api_key_encrypted, default_model, max_tokens_per_request, daily_token_limit, tokens_used_today, last_reset_date, auto_analyze_cvs, auto_generate_profiles, auto_match_candidates, enable_async_processing, retry_on_failure, max_retries, updated_at, updated_by_id) FROM stdin;
\.


--
-- Data for Name: ai_services_ailog; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_services_ailog (id, action, prompt, response, model_used, tokens_input, tokens_output, execution_time, success, error_message, created_at, candidate_id, created_by_id, profile_id) FROM stdin;
3	cv_analysis	Análisis masivo de CV: Curriculum+-+Mario+Cruz-1.pdf	Profesional con más de 19 años de experiencia en seguridad patrimonial y servicios financieros. Trayectoria consolidada iniciando en protección patrimonial y coordinación de seguridad para empresas importantes como Coca Cola, evolucionando exitosamente hacia el sector financiero en Banco Azteca donde ha ascendido desde ejecutivo hasta gerente de servicios financieros. Amplia experiencia en manejo de personal, capacitación, atención al cliente y operaciones bancarias. Perfil orientado a resultado	claude-3-sonnet-20240229	1934	2392	29.473803281784058	t		2025-11-25 17:48:58.68795+00	5	1	\N
4	cv_analysis	Análisis masivo de CV: Curriculum--LMND.pdf	Profesional del sector bancario con 14 años de experiencia progresiva en Banorte, especializado en gestión de sucursales, colocación de productos financieros y administración de equipos comerciales. Trayectoria destacada desde posiciones operativas hasta nivel directivo, con fuerte orientación a resultados comerciales. Experto en análisis crediticio, desarrollo de clientes personas físicas, y productos digitales bancarios. Certificado por la AMIB y con formación continua en normativa financiera 	claude-3-sonnet-20240229	1470	2144	27.096825122833252	t		2025-11-25 17:53:28.587453+00	6	7	\N
5	cv_analysis	Análisis masivo de CV: Curriculum-Sonia-Mtz---ok.pdf	Gerente de Marketing con más de 20 años de experiencia profesional, destacando 10+ años en gestión y desarrollo de marcas reconocidas a nivel nacional e internacional. Trayectoria consolidada en Carvajal Educación (11 años) donde ascendió desde Asistente de Mercadeo hasta Gerente de Trade Marketing, gestionando presupuestos superiores a 20 millones de pesos. Experta en estrategias de marketing integral, comunicación, desarrollo de campañas publicitarias, trade marketing, category management y ge	claude-3-sonnet-20240229	2985	3649	46.3501558303833	t		2025-11-25 17:54:14.94788+00	7	7	\N
7	cv_analysis	Análisis masivo de CV: CVJULIANCORTESRODRIGUEZ.pdf	Profesional con más de 11 años de experiencia en sectores financiero, comercial y seguros. Licenciado titulado en Administración y Finanzas con especialidad en Riesgo Financiero y Comercio Exterior. Trayectoria destacada en puestos gerenciales y de coordinación, con experiencia en Banco Azteca como Gerente de Servicios Financieros, gestión administrativa en sector agrícola, dirección comercial en industria de bebidas y coordinación de oficinas en el sector asegurador. Perfil orientado a resultad	claude-3-sonnet-20240229	880	1242	40.19066500663757	t		2025-11-25 19:26:48.464877+00	9	7	2
8	cv_analysis	Análisis masivo de CV: CVNohemiCortes (1).pdf	Licenciada en Administración de Empresas con más de 10 años de experiencia desarrollando habilidades en innovación, liderazgo, formación de equipos de alto desempeño y análisis de datos. Perfil orientado a la gestión empresarial con fuerte capacidad de comunicación asertiva y evaluación de riesgos.	claude-3-sonnet-20240229	602	766	31.052265405654907	t		2025-11-25 19:27:19.536189+00	\N	7	2
12	cv_analysis	Análisis masivo de CV: MARTY+CV.pdf	Profesional altamente competente con más de 34 años de experiencia en gestión empresarial, ventas, liderazgo y operaciones. Trayectoria sólida en el sector bancario (23 años), logística y actualmente en mensajería. Especializado en ventas PYME, gestión de equipos, optimización de operaciones y estrategia comercial. Experiencia comprobada en incremento de ventas, liderazgo de equipos multidisciplinarios y gestión de centros de distribución. Formación en Administración de Empresas con especialidad	claude-3-sonnet-20240229	1739	2097	47.82514452934265	t		2025-11-26 23:27:51.759154+00	13	7	2
1	cv_analysis	Análisis masivo de CV: Alejandro_Garcia_Manzano_CV_2025_ENG_V2.pdf	Ingeniero Eléctrico con m├ís de 13 años de experiencia especializado en gestión de productos y desarrollo de negocios en el sector eléctrico e iluminación. Experto en gestión del ciclo de vida de productos con track record comprobado manejando portafolios multimillonarios ($62 MUSD). Historial sólido en lanzamiento de nuevos productos, optimización de rentabilidad, y liderazgo de equipos cross-funcionales. Combina conocimiento técnico profundo en ingeniería eléctrica con habilidades comerciales e	claude-3-sonnet-20240229	2062	2165	33.35540819168091	t		2025-11-25 17:47:59.734272+00	3	1	\N
2	cv_analysis	Análisis masivo de CV: Curriculo (1).pdf	Ejecutivo senior con 18 años de experiencia especializada en microfinanzas, crédito y cobranza. Trayectoria sólida en instituciones financieras liderando operaciones regionales y nacionales, con enfoque en microcréditos. Experto en recuperación de cartera, expansión comercial y gestión de equipos numerosos. Ha demostrado capacidad para aperturar nuevas regiones, gestionar carteras superiores a 400 millones de pesos y liderar equipos de m├ís de 140 colaboradores. Formación académica robusta con do	claude-3-sonnet-20240229	1375	2123	29.45277500152588	t		2025-11-25 17:48:29.206261+00	4	1	\N
6	cv_analysis	Análisis masivo de CV: Leonardo Albert Cv (1).pdf	Estudiante avanzado de Desarrollo de Software Multiplataforma con formación técnica en Electromec├ínica Industrial. Perfil junior con aproximadamente 1 año de experiencia pr├íctica en desarrollo de aplicaciones web y sistemas IoT a través de proyectos académicos. Demuestra competencia en tecnologías modernas como PHP, Laravel, React y JavaScript, con capacidad para desarrollar soluciones full-stack. Posee una combinación ├║nica de habilidades técnicas en software y conocimientos de hardware, lo que	claude-3-sonnet-20240229	1367	1856	25.843990564346313	t		2025-11-25 17:54:40.797538+00	8	7	\N
9	cv_analysis	Análisis masivo de CV: Leonardo Albert Cv (1).pdf	Estudiante de Desarrollo de Software Multiplataforma con formación técnica en electromec├ínica industrial, enfocado en el desarrollo de soluciones web innovadoras. Cuenta con experiencia pr├íctica en el desarrollo de aplicaciones web utilizando tecnologías modernas como PHP, Laravel, React y JavaScript, con especialización en sistemas IoT. Ha demostrado capacidad para desarrollar proyectos completos desde la concepción hasta la implementación, incluyendo sistemas de gestión clínica, control de inv	claude-3-sonnet-20240229	1367	1781	46.243053913116455	t		2025-11-25 19:59:00.344991+00	8	7	2
10	cv_analysis	Análisis masivo de CV: CV_Eliezer.pdf	Profesional con 9 años de experiencia en posiciones gerenciales de alto nivel en sectores financiero, telecomunicaciones y servicios digitales. Especializado en gestión de operaciones comerciales, desarrollo de estrategias de negocio, administración de productos financieros y liderazgo de equipos multidisciplinarios. Amplia experiencia en microfinanzas, colocación de créditos, cobranza y desarrollo de productos digitales. Con dos maestrías y certificaciones en el sector financiero, ha demostrado	claude-3-sonnet-20240229	3005	2303	57.990472078323364	t		2025-11-26 23:25:57.343545+00	11	7	2
11	cv_analysis	Análisis masivo de CV: CV_JING_2025.pdf	Líder estratégico con 25 años de experiencia en gestión de operaciones, desarrollo de negocios y servicios financieros. Experto en administración de P&L, optimización de procesos y creación de equipos de alto rendimiento. Historial comprobado en el lanzamiento de nuevas unidades de negocio rentables, implementación de sistemas de gestión de calidad y reducción significativa de costos operativos. Especialista en transformación organizacional, con enfoque en crecimiento sostenible, innovación de m	claude-3-sonnet-20240229	3368	2990	66.54698491096497	t		2025-11-26 23:27:03.922361+00	12	7	2
\.


--
-- Data for Name: ai_services_aiprompttemplate; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_services_aiprompttemplate (id, name, analysis_type, prompt_template, system_message, is_active, description, max_tokens, temperature, created_at, updated_at, created_by_id) FROM stdin;
\.


--
-- Data for Name: ai_services_candidateprofilematching; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_services_candidateprofilematching (id, overall_score, technical_skills_score, soft_skills_score, experience_score, education_score, location_score, salary_score, matching_analysis, strengths, gaps, recommendations, created_at, candidate_id, created_by_id, profile_id) FROM stdin;
2	42	15	30	65	100	0	0		[]	[]		2025-11-25 19:50:02.898511+00	9	1	2
3	28	15	45	25	40	20	25	Leonardo presenta un perfil técnico junior orientado al desarrollo web full-stack, con experiencia principalmente académica y 1 año de experiencia profesional. Sin embargo, el puesto de Gerente de Producto requiere un perfil completamente diferente: estratégico, con enfoque en productos financieros, 4 años de experiencia y nivel de Licenciatura. Existe un desajuste fundamental entre las competencias técnicas de desarrollo de software de Leonardo y las competencias estratégicas, de negocio financiero y gestión de producto que demanda la posición. Leonardo no tiene experiencia documentada en el sector financiero, conocimiento de regulación CNBV, diseño de productos financieros, ni metodologías como CANVAS. Su nivel educativo (Técnico) est├í por debajo del requerido (Licenciatura), y su experiencia (1 año) es significativamente menor a los 4 años solicitados. La ubicación también presenta un desafío, ya que el puesto requiere presencia en Morelia y Leonardo est├í en Toluca sin indicación de disponibilidad para reubicación.	["Cuenta con ingl├®s b├ísico que cumple el requisito m├¡nimo del puesto", "Demuestra capacidades de trabajo en equipo y colaboraci├│n efectiva", "Posee habilidades de resoluci├│n de problemas y an├ílisis", "Muestra creatividad, una competencia valorada en el puesto", "Tiene mentalidad de aprendizaje continuo que podr├¡a facilitar transici├│n de carrera"]	["Carece completamente de experiencia en el sector financiero y productos financieros digitales", "No tiene conocimiento demostrado de regulaci├│n CNBV ni del sistema financiero mexicano", "Ausencia total de experiencia en metodolog├¡as de innovaci├│n como CANVAS", "No muestra experiencia en estudios de mercado ni an├ílisis de datos para decisiones de negocio", "D├®ficit de 3 a├▒os de experiencia (tiene 1, requiere 4)", "Nivel educativo inferior al requerido (T├®cnico vs Licenciatura)", "Sin experiencia en gesti├│n de productos o liderazgo de proyectos estrat├®gicos", "Ubicaci├│n geogr├ífica no compatible sin opci├│n remota/h├¡brida", "Perfil t├®cnico de desarrollo vs perfil estrat├®gico de negocio requerido", "No demuestra pensamiento estrat├®gico ni experiencia en orientaci├│n al cliente desde perspectiva de producto"]	No se recomienda avanzar con este candidato para la posición de Gerente de Producto. El desajuste es fundamental: Leonardo tiene un perfil de desarrollador web junior mientras que el puesto requiere un gerente de producto senior con experiencia específica en el sector financiero. Para que Leonardo pudiera ser considerado para roles similares en el futuro, necesitaría: 1) Completar una Licenciatura, preferiblemente en ├íreas de negocio, administración o finanzas, 2) Adquirir mínimo 3 años adicionales de experiencia específica en productos financieros digitales, 3) Obtener conocimientos profundos del sector financiero mexicano y regulación CNBV, 4) Desarrollar competencias en gestión de producto, estudios de mercado y metodologías de innovación, 5) Transicionar su carrera desde desarrollo técnico hacia roles de producto/negocio. Leonardo sería m├ís adecuado para posiciones de Desarrollador Web Full-Stack, Desarrollador Frontend/Backend o roles técnicos similares acordes a su perfil actual.	2025-11-25 19:59:00.333053+00	8	7	2
4	78	82	90	95	85	40	60	Eliezer Godinez Ramos presenta un perfil muy sólido para la posición de Gerente de Producto. Con 9 años de experiencia (superando ampliamente los 4 requeridos) y una Maestría (excediendo la Licenciatura requerida), demuestra un desarrollo profesional destacado. Su experiencia en el sector financiero es relevante, particularmente su conocimiento de marcos regulatorios CNBV y CONDUSEF, productos financieros, microfinanzas SOFOM, créditos empresariales y administración de fondos de inversión, con Certificación AMIB 3. Maneja herramientas de an├ílisis (Excel avanzado, KPI's, ERP/CRM, an├ílisis de estados financieros) fundamentales para decisiones basadas en datos. Sus habilidades blandas son excepcionales: pensamiento estratégico, liderazgo, planeación estratégica, innovación y enfoque a resultados se alinean perfectamente con el rol. Las principales brechas incluyen: falta de experiencia específica en BanRegio o Afirme, no hay mención explícita de productos digitales financieros ni metodologías CANVAS, y no se evidencian estudios de mercado formales. La ubicación representa un desafío significativo (Torreón vs Morelia, sin opción remota/híbrida). El salario de $54,000 podría ser bajo para su nivel de experiencia actual como Gerente Divisional.	["Amplia experiencia en sector financiero (9 a├▒os) con conocimiento profundo de productos financieros y microfinanzas", "Dominio de marcos regulatorios CNBV y CONDUSEF, cr├¡tico para el cumplimiento normativo", "Certificaci├│n AMIB 3 que valida su expertise en productos financieros", "Excelentes habilidades de an├ílisis: Excel avanzado, KPI's, interpretaci├│n de estados financieros", "Habilidades blandas extraordinarias: pensamiento estrat├®gico, liderazgo, innovaci├│n, planeaci├│n estrat├®gica", "Experiencia gerencial probada con enfoque a resultados y toma de decisiones", "Nivel educativo superior al requerido (Maestr├¡a vs Licenciatura)", "Conocimiento de ERP/CRM y herramientas de gesti├│n empresarial", "Experiencia en elaboraci├│n de presupuestos y control financiero"]	["Sin experiencia espec├¡fica mencionada en BanRegio o Afirme (instituciones preferidas)", "No hay evidencia expl├¡cita de dise├▒o o desarrollo de productos digitales financieros", "Falta menci├│n de metodolog├¡a CANVAS u otras metodolog├¡as de innovaci├│n espec├¡ficas", "No se documentan estudios de mercado formales o extracci├│n de datos con ese prop├│sito", "Ubicaci├│n geogr├ífica incompatible: Torre├│n vs Morelia sin modalidad remota/h├¡brida", "Ingl├®s b├ísico-conversacional podr├¡a limitar en contextos internacionales", "El salario ofrecido ($54K) podr├¡a estar por debajo de sus expectativas actuales como Gerente Divisional", "No se menciona experiencia espec├¡fica con plataformas de banca digital o fintech"]	Se recomienda CONSIDERAR SERIAMENTE a este candidato con las siguientes acciones: 1) Explorar inmediatamente su disponibilidad y apertura para reubicación a Morelia, o negociar esquema híbrido/remoto dado su alto potencial. 2) Durante entrevista, profundizar en su experiencia con productos digitales y validar capacidad de adaptación al ecosistema digital financiero. 3) Evaluar su conocimiento o capacidad de aprendizaje r├ípido de metodologías como CANVAS y design thinking. 4) Discutir expectativas salariales considerando que su experiencia y nivel actual sugieren una compensación superior a $54K; evaluar paquete total incluyendo bonos y beneficios. 5) Aprovechar su sólida base en regulación financiera y certificación AMIB como ventaja competitiva. 6) Validar casos específicos donde haya realizado an├ílisis de mercado o propuesto mejoras a productos. 7) Su perfil gerencial y experiencia superan los requisitos mínimos, lo que podría traducirse en resultados acelerados. La decisión final debe equilibrar el excelente fit técnico y de competencias contra los desafíos de ubicación y expectativas salariales.	2025-11-26 23:25:57.331234+00	11	7	2
5	78	85	90	95	100	40	30	Joel Iv├ín N├║ñez Gutiérrez presenta un perfil sumamente sólido con 25 años de experiencia en el sector financiero, específicamente en instituciones de crédito y empeño. Su experiencia como Director General demuestra capacidad de liderazgo estratégico y manejo integral de operaciones financieras. Posee habilidades técnicas muy alineadas con la posición: desarrollo de productos financieros, an├ílisis financiero, implementación de sistemas de calidad, diseño de KPIs y modelos de negocio. Su experiencia en gestión de P&L, expansión de sucursales y optimización de procesos es invaluable para un rol de Gerente de Producto. Las habilidades blandas son excepcionales, destacando su pensamiento estratégico, orientación a resultados e innovación. Sin embargo, existen dos consideraciones importantes: 1) La ubicación representa un desafío ya que est├í en León, Guanajuato y la posición es en Morelia sin modalidad remota/híbrida, lo que requeriría reubicación. 2) El salario ofrecido ($54,000) est├í significativamente por debajo del nivel de compensación esperado para alguien con su experiencia ejecutiva y trayectoria, lo que podría ser un obst├ículo para el reclutamiento. A pesar de estas brechas, su perfil técnico y experiencial es superior a los requisitos solicitados.	["M├ís de 25 a├▒os de experiencia en sector financiero, excediendo ampliamente los 4 a├▒os requeridos", "Experiencia directa en desarrollo de productos financieros y modelos de negocio", "S├│lido conocimiento en an├ílisis financiero, gesti├│n de cr├®dito y an├ílisis de datos", "Experiencia comprobada en implementaci├│n de sistemas de calidad (ISO 9001-2015) y optimizaci├│n de procesos", "Expertise en dise├▒o de KPIs y m├®tricas para toma de decisiones estrat├®gicas", "Habilidades blandas excepcionales: pensamiento estrat├®gico, liderazgo, innovaci├│n y orientaci├│n a resultados", "Conocimiento en herramientas tecnol├│gicas (CRM, ERP, Office avanzado)", "Cumple con el requisito de educaci├│n (Licenciatura)", "Experiencia en expansi├│n y apertura de sucursales que demuestra visi├│n estrat├®gica de mercado", "Nivel de ingl├®s suficiente para cubrir el requisito b├ísico solicitado"]	["Ubicaci├│n geogr├ífica: reside en Le├│n, Guanajuato y el puesto es presencial en Morelia, requerir├¡a reubicaci├│n", "Desajuste salarial significativo: el salario ofrecido ($54,000) no corresponde al nivel ejecutivo y experiencia del candidato", "No se menciona experiencia espec├¡fica en bancos como BanRegio o Afirme (aunque s├¡ en instituciones financieras)", "No se especifica experiencia directa con regulaci├│n CNBV, aunque su trayectoria sugiere conocimiento del marco regulatorio", "Experiencia principalmente en casas de empe├▒o vs. banca tradicional o productos digitales financieros puros", "El perfil del candidato sugiere compensaci├│n y nivel jer├írquico de Director/VP, no de Gerencia media", "Posible sobre-calificaci├│n que podr├¡a generar insatisfacci├│n o falta de reto profesional en la posici├│n"]	Se recomienda ENTREVISTAR al candidato con las siguientes consideraciones: 1) SALARIO: Revisar y ajustar la banda salarial ofrecida, ya que $54,000 mensuales está muy por debajo del mercado para su nivel de experiencia. Considerar una oferta entre $80,000-$120,000 mensuales para ser competitivos. 2) UBICACIÓN: Explorar si existe disposición real para reubicarse a Morelia o evaluar la posibilidad de esquema híbrido dada su experiencia. 3) NIVEL DE POSICIÓN: Considerar si sería más apropiado ofrecerle un rol de mayor jerarquía (Director de Producto o VP de Innovación) que aproveche mejor su experiencia ejecutiva. 4) VALIDAR: Durante entrevistas, profundizar en su experiencia específica con metodologías CANVAS, productos digitales financieros y conocimiento de regulación CNBV. 5) EXPECTATIVAS: Discutir abiertamente sus expectativas de desarrollo profesional para asegurar que el rol represente un reto atractivo y no una regresión en su carrera. Si la organización puede ajustar compensación y/o nivel de responsabilidad, este candidato aportaría valor excepcional. De lo contrario, existe alto riesgo de que decline la oferta o presente rotación temprana por insatisfacción.	2025-11-26 23:27:03.914565+00	12	7	2
6	58	45	75	85	100	100	40	Martín Aguilar es un profesional con 34 años de experiencia y sólida trayectoria en gestión operativa, logística, y servicios financieros tradicionales (banca, contabilidad, colocación de préstamos). Su perfil destaca por habilidades directivas consolidadas y capacidad para liderar equipos. Sin embargo, presenta brechas significativas respecto al perfil solicitado: no se evidencia experiencia específica en desarrollo de productos financieros digitales, metodologías de innovación como CANVAS, ni trabajo con instituciones específicas mencionadas (BanRegio, Afirme). Su experiencia parece m├ís orientada a operaciones, logística y ventas tradicionales que a gestión estratégica de productos con enfoque en innovación digital. La expectativa salarial puede estar por encima del rango ofrecido considerando su nivel de experiencia. El idioma inglés cumple con el requisito b├ísico. La ubicación en Morelia es compatible.	["M├ís de 30 a├▒os de experiencia en roles de gesti├│n y liderazgo", "Conocimiento del sector financiero desde perspectiva operativa y comercial (colocaci├│n de pr├®stamos, operaciones bancarias)", "Excelentes habilidades blandas: liderazgo, planificaci├│n estrat├®gica, capacitaci├│n y motivaci├│n de equipos", "Nivel educativo cumple con el requisito (Licenciatura)", "Ubicaci├│n geogr├ífica compatible (Morelia, Michoac├ín)", "Ingl├®s nivel B2 supera el requisito b├ísico solicitado", "Experiencia en atenci├│n al cliente y t├®cnicas de venta", "Capacidad demostrada en resoluci├│n de problemas y organizaci├│n"]	["No se evidencia experiencia espec├¡fica en dise├▒o y desarrollo de productos financieros digitales", "Ausencia de experiencia documentada con instituciones financieras espec├¡ficas mencionadas (BanRegio, Afirme)", "No se menciona conocimiento de metodolog├¡as de innovaci├│n como CANVAS", "Falta experiencia demostrable en an├ílisis de datos avanzado para toma de decisiones estrat├®gicas", "No se evidencia conocimiento espec├¡fico de regulaci├│n CNBV", "Ausencia de experiencia en estudios de mercado y extracci├│n de datos", "Perfil m├ís operativo/log├¡stico que estrat├®gico-innovador en productos", "Posible desajuste salarial: 34 a├▒os de experiencia vs salario fijo de $54,000 mensuales", "No se menciona experiencia en productos digitales o transformaci├│n digital"]	Se recomienda una entrevista exploratoria para evaluar: 1) Disposición y capacidad de transición desde roles operativos hacia gestión estratégica de productos, 2) Conocimiento real del ecosistema fintech y productos digitales financieros, 3) Expectativas salariales reales considerando el rango ofrecido ($54K), 4) Experiencia pr├íctica con regulación financiera y CNBV, 5) Familiaridad con metodologías ├ígiles e innovación. Considerar capacitación intensiva en metodologías de diseño de productos digitales, an├ílisis de datos y herramientas de innovación si se decide avanzar. Podría ser valioso para roles m├ís operativos o de implementación, pero requeriría desarrollo significativo para el rol estratégico-creativo de Gerente de Producto descrito.	2025-11-26 23:27:51.749681+00	13	7	2
\.


--
-- Data for Name: ai_services_cvanalysis; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_services_cvanalysis (id, document_file, extracted_text, parsed_data, ai_summary, strengths, weaknesses, recommended_positions, status, error_message, created_at, completed_at, processing_time, candidate_id, created_by_id) FROM stdin;
1	candidates/2025/11/Alejandro_Garcia_Manzano_CV_2025_ENG_V2.pdf	P├ígina 1 de 2 \n Alejandro García Manzano   \nCima 16,  Izcalli San Pablo, Tultitl├ín  \nEstado de México  \nT: (+52) 55 3664 3986  \nE: applemild@gmail.com  \n \n \nProfile.  \n \nElectrical engineer passionate about innovation with 5+ years of experience in \nmanaging and developing electrical products for the industry. Successfully designed \nand executed product go-to-market strategies aligned with business objectives. \nManaged comple te product lifecycle including roadmaps, launches, and \nenhancements, prioritizing customer needs. Conducted market and competitive \nanalyses to identify growth opportunities and make data -driven decisions. \nConsistently exceeded profitability and revenue goa ls. Actively led cross -functional \nteams to ensure effective strategy execution and business sustainability.  \n  \n \nEducation.  \n \nElectrical & Electronics Engineering  \nUniversidad Nacional Autónoma de México  \n2004  -  2009  \n \nHard Skills.  \n \n´éÀ Product lifecycle m anagement and  \nroadmap creation . \n \n´éÀ Data analysis, visualization and deriving in \nactionable insights.  \n \n´éÀ Expertise in competitor analysis, customer \nsegmentation an d industry trends \nidentification.  \n \n´éÀ Ideation, prototyping, and market launch \nstrategies for new products.  \n \n´éÀ Traditional and agile -scrum methodologies.  \n \n´éÀ Pricing strategies, profit margin \noptimization, and cost analysis.  \n \n´éÀ Advance proficiency in excel and Power BI.  \n \n´éÀ Hands -on experience with Jira for task \ntracking and project execution . \n \n´éÀ SAP &  Salesforce for resource planning and \ncustomer relationship management.  \n \n´éÀ Depth knowledge of electrical regulations \nand product certification process.  \n \n \n \n  \nProfessional Experience.  \n \nProduct Manager México & LATAM  \nEaton GEIS  | 2019  -  2024  \n \n´éÀ Managed a $62  MUSD product portfolio, driving profitability and \nstrategic growth across multiple markets . \n \n´éÀ Spearheaded growth i nitiatives by defining KPIs, sales goals, and \nregional strategies, resulting in increased market penetration.  \n \n´éÀ Developed a unified pricing strategy for Mexi co and South America, \nachieving an 8% revenue increase . \n \n´éÀ Led New Product Development (NPD) initiatives, collaborating with \nengineering to launch 4 new products, contributing to the vit ality \nmetric and generating $3  MUSD in revenue.  \n \n´éÀ Directed the mark eting perspective for the Innovation Ideas Program, \nsecuring one patent and two IP filings over three years . \n \n´éÀ Improved demand forecast accur acy to 72% by implementing SIOP \nprocess enhancements aligned with industry benchmarks.  \n \n´éÀ Created a comprehensive playbook for t he Oil & Gas market, \noutlining market size, value propositions, and regional opportunities.  \n \n´éÀ Negotiated co st-effective vendor  agreements, achieving 8% -10% cost \nreductions while ensuring compliance with specifications and \ncertifications.  \n \nSaving Ener gy Project Engineer  \nPanasonic  | 2016  -  2019   \n \n´éÀ Developed an LED lighting fixtures portfolio for industrial applications \nthrough OEM partnerships, securing projects valued at $3  MMXN \nannually . \n \n´éÀ Headed  the design, engin eering, and execution of a $14  MMXN solar \nPV roadway lighting project, ensuring timely delivery and regulatory \ncompliance.  \n\nP├ígina 2 de 2 \n Alejandro García Manzano   \nCima 16,  Izcalli San Pablo, Tultitl├ín  \nEstado de México  \nT: (+52) 55 3664 3986  \nE: applemild@gmail.com  \n \n \nLanguage s. \n \n´éÀ Spanish  -  Native  Speaker \n \n´éÀ English  -  Advance  Proficiency \n \nSoft Skills.  \n \n´éÀ Leadership and collaboration to drive \ncross -functional projects.  \n \n´éÀ Strong communication skills for effective \nstakeholders engage and alignment.  \n \n´éÀ Strategic problem -solving and decision \nmaking, backed by data analysis.  \n \n´éÀ Negotiation to foster win -win partnerships \nand optimized results.  \n \n´éÀ Customer -focus mindset with commitment \nto understand ing and exceeding customer \nneeds.  \n \n´éÀ Adaptability and resilience in dynamic and \nfast-paced environments,  \n \n \n \n \n \n \n \n \n \n \n \n \nScan to view my LinkedIn profile  \n \n     \n \n  \n´éÀ Led design and coordination of lighting  studies , ensuring compliance \nwith Mexican standards and specific customer requirements.  \n \n´éÀ Managed on -site installation teams for LED lighting projects, \nincluding hiring, contracting, and coordinating solution integrators.  \n \n´éÀ Designed and implemented 7 remote energy monitoring projects, \nworth $1.2  MMXN, optimizing energy management systems for \nindustrial applications.  \n \nProduct Manager Jr  \nHavells México (Now Lumiance)  | 2012 -201 6 \n \n´éÀ Built  along R+D, a competitive lighting solution portfolio and executed \ngo-to-market strategies for HID and LFL lamps.  \n \n´éÀ Defined product mix, pricing strategies, and channel segmentation, \ndriving increased market penetration.  \n \n´éÀ Monitored KPIs and led cross -functional efforts to meet revenue and \nprofitability targets.  \n \n´éÀ Managed product lifecycle and localized glob al roadmaps, ensuring \ncompliance with Mexican regulations and market needs.  \n \n´éÀ Optimized demand forecasts and inventory management to prevent \nstock outs  and improve supply chain efficiency.  \n \n´éÀ Negotiated cost -effective agreements with global vendors, \nbalancing profitability and competitive pricing.  \n \n´éÀ Ensured reg ulatory compliance by coordinating product testing with \naccredited laboratories (ANCE/NYSE), strengthening market \npositioning.  \n \nMarketing Intern  \nHavells México (Now Lumiance)  | 2011 -2012  \n \n´éÀ Conducted market analysis to identif y trends, pricing strategies, and \ngrowth opportunities.  \n \n´éÀ Designed interactive reports and dashboards to track sales \nperformance and market insights.  \n \n´éÀ Created and reviewed technical documentation, datasheets, and \ncatalogs for commercial and promotional us age. \n \n´éÀ Delivered technical and commercial training for sales teams, \ndistributors, lighting designers, and OEM partners.  \n \n´éÀ Coordinat ed vendor activities for marketing assets, events, and trade \nshows, enhancing brand visibility.	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Avanzado", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Ingenier├¡a El├®ctrica y Electr├│nica", "institucion": "Universidad Nacional Aut├│noma de M├®xico", "anio_graduacion": "2009"}], "fortalezas": ["Gesti├│n exitosa de portafolios de alto valor con impacto directo en P&L", "Capacidad comprobada para generar crecimiento de ingresos (8% incremento en revenue)", "Experiencia s├│lida en desarrollo e innovaci├│n de productos (4 lanzamientos exitosos)", "Habilidades anal├¡ticas avanzadas con herramientas como Power BI y Excel", "Conocimiento t├®cnico profundo en ingenier├¡a el├®ctrica y regulaciones", "Experiencia internacional en mercados de LATAM", "Historial de mejora en eficiencia operacional (forecast accuracy 72%)", "Competencias en negociaci├│n logrando reducciones de costos significativas", "Versatilidad: experiencia desde pasant├¡as hasta posiciones senior de liderazgo"], "areas_de_mejora": ["No se mencionan certificaciones profesionales formales en Product Management", "Podr├¡a beneficiarse de certificaciones en metodolog├¡as Agile/Scrum formales", "No se menciona experiencia directa gestionando equipos (n├║mero de reportes directos)", "Experiencia principalmente concentrada en sector el├®ctrico/iluminaci├│n, podr├¡a diversificar industrias", "No se evidencian certificaciones en herramientas espec├¡ficas (Power BI, SAP, Salesforce)", "Falta evidencia de experiencia en marketing digital o e-commerce"], "certificaciones": [], "datos_personales": {"email": "applemild@gmail.com", "ciudad": "Tultitl├ín", "estado": "Estado de M├®xico", "telefono": "+52 55 3664 3986", "nombre_completo": "Alejandro Garc├¡a Manzano"}, "experiencia_laboral": [{"logros": ["Gestion├│ portafolio de productos valorado en $62 MUSD", "Desarroll├│ estrategia de precios unificada logrando 8% de incremento en ingresos", "Lider├│ NPD lanzando 4 nuevos productos generando $3 MUSD en ingresos", "Asegur├│ una patente y dos registros de propiedad intelectual", "Mejor├│ precisi├│n de forecast de demanda a 72%", "Negocio reducciones de costos del 8-10% con proveedores"], "puesto": "Product Manager M├®xico & LATAM", "empresa": "Eaton GEIS", "periodo": "2019 - 2024", "descripcion": "Gesti├│n de portafolio de productos de $62 MUSD, impulsando rentabilidad y crecimiento estrat├®gico en m├║ltiples mercados"}, {"logros": ["Desarroll├│ portafolio de luminarias LED asegurando proyectos de $3 MMXN anuales", "Dirigi├│ proyecto de iluminaci├│n solar PV por $14 MMXN cumpliendo tiempos y regulaciones", "Dise├▒├│ e implement├│ 7 proyectos de monitoreo remoto de energ├¡a por $1.2 MMXN", "Lider├│ estudios de iluminaci├│n asegurando cumplimiento con normas mexicanas"], "puesto": "Saving Energy Project Engineer", "empresa": "Panasonic", "periodo": "2016 - 2019", "descripcion": "Desarrollo de portafolio de luminarias LED para aplicaciones industriales y gesti├│n de proyectos de energ├¡a solar"}, {"logros": ["Construy├│ portafolio competitivo de soluciones de iluminaci├│n con R+D", "Defini├│ mix de productos, estrategias de precios y segmentaci├│n de canales", "Optimiz├│ forecasts de demanda y gesti├│n de inventario", "Negoci├│ acuerdos efectivos con proveedores globales", "Asegur├│ cumplimiento regulatorio coordinando pruebas con laboratorios acreditados"], "puesto": "Product Manager Jr", "empresa": "Havells M├®xico (Now Lumiance)", "periodo": "2012 - 2016", "descripcion": "Construcci├│n de portafolio competitivo de soluciones de iluminaci├│n y ejecuci├│n de estrategias go-to-market"}, {"logros": ["Realiz├│ an├ílisis de mercado identificando tendencias y oportunidades de crecimiento", "Dise├▒├│ reportes interactivos y dashboards para tracking de ventas", "Cre├│ documentaci├│n t├®cnica, datasheets y cat├ílogos", "Imparti├│ capacitaciones t├®cnicas y comerciales a equipos de ventas y distribuidores", "Coordin├│ actividades de proveedores para eventos y ferias comerciales"], "puesto": "Marketing Intern", "empresa": "Havells M├®xico (Now Lumiance)", "periodo": "2011 - 2012", "descripcion": "An├ílisis de mercado, creaci├│n de reportes interactivos y documentaci├│n t├®cnica"}], "habilidades_blandas": ["Liderazgo y colaboraci├│n en proyectos cross-funcionales", "Comunicaci├│n efectiva con stakeholders", "Resoluci├│n estrat├®gica de problemas basada en datos", "Negociaci├│n para crear alianzas ganar-ganar", "Mentalidad centrada en el cliente", "Adaptabilidad y resiliencia en entornos din├ímicos"], "resumen_profesional": "Ingeniero El├®ctrico con m├ís de 13 a├▒os de experiencia especializado en gesti├│n de productos y desarrollo de negocios en el sector el├®ctrico e iluminaci├│n. Experto en gesti├│n del ciclo de vida de productos con track record comprobado manejando portafolios multimillonarios ($62 MUSD). Historial s├│lido en lanzamiento de nuevos productos, optimizaci├│n de rentabilidad, y liderazgo de equipos cross-funcionales. Combina conocimiento t├®cnico profundo en ingenier├¡a el├®ctrica con habilidades comerciales estrat├®gicas, logrando incrementos consistentes en ingresos y penetraci├│n de mercado. Experiencia significativa en mercados de M├®xico y LATAM.", "habilidades_tecnicas": ["Product lifecycle management y creaci├│n de roadmaps", "An├ílisis de datos y visualizaci├│n en Power BI", "An├ílisis de competencia y segmentaci├│n de clientes", "Desarrollo de nuevos productos (NPD)", "Metodolog├¡as tradicionales y agile-scrum", "Estrategias de precios y optimizaci├│n de m├írgenes", "Excel avanzado", "Jira para seguimiento de tareas", "SAP y Salesforce", "Conocimiento de regulaciones el├®ctricas y certificaciones", "Dise├▒o e ingenier├¡a de proyectos de iluminaci├│n", "Sistemas de energ├¡a solar PV", "Gesti├│n de forecast y SIOP"], "posiciones_recomendadas": ["Senior Product Manager - Sector Industrial/El├®ctrico", "Product Director - Manufacturing/Industrial Equipment", "Business Development Manager - LATAM", "Head of Product - Electrical/Energy Solutions", "Portfolio Manager - Industrial Products", "Innovation Manager - Electrical/Energy Sector", "Commercial Director - Technical Products LATAM", "Strategic Product Lead - B2B Industrial Solutions", "General Manager - Product Lines (Electrical/Energy)", "VP of Product Management - Manufacturing/Industrial"], "a├▒os_experiencia_total": 13}	Ingeniero Eléctrico con m├ís de 13 años de experiencia especializado en gestión de productos y desarrollo de negocios en el sector eléctrico e iluminación. Experto en gestión del ciclo de vida de productos con track record comprobado manejando portafolios multimillonarios ($62 MUSD). Historial sólido en lanzamiento de nuevos productos, optimización de rentabilidad, y liderazgo de equipos cross-funcionales. Combina conocimiento técnico profundo en ingeniería eléctrica con habilidades comerciales estratégicas, logrando incrementos consistentes en ingresos y penetración de mercado. Experiencia significativa en mercados de México y LATAM.	["Gesti├│n exitosa de portafolios de alto valor con impacto directo en P&L", "Capacidad comprobada para generar crecimiento de ingresos (8% incremento en revenue)", "Experiencia s├│lida en desarrollo e innovaci├│n de productos (4 lanzamientos exitosos)", "Habilidades anal├¡ticas avanzadas con herramientas como Power BI y Excel", "Conocimiento t├®cnico profundo en ingenier├¡a el├®ctrica y regulaciones", "Experiencia internacional en mercados de LATAM", "Historial de mejora en eficiencia operacional (forecast accuracy 72%)", "Competencias en negociaci├│n logrando reducciones de costos significativas", "Versatilidad: experiencia desde pasant├¡as hasta posiciones senior de liderazgo"]	["No se mencionan certificaciones profesionales formales en Product Management", "Podr├¡a beneficiarse de certificaciones en metodolog├¡as Agile/Scrum formales", "No se menciona experiencia directa gestionando equipos (n├║mero de reportes directos)", "Experiencia principalmente concentrada en sector el├®ctrico/iluminaci├│n, podr├¡a diversificar industrias", "No se evidencian certificaciones en herramientas espec├¡ficas (Power BI, SAP, Salesforce)", "Falta evidencia de experiencia en marketing digital o e-commerce"]	["Senior Product Manager - Sector Industrial/El├®ctrico", "Product Director - Manufacturing/Industrial Equipment", "Business Development Manager - LATAM", "Head of Product - Electrical/Energy Solutions", "Portfolio Manager - Industrial Products", "Innovation Manager - Electrical/Energy Sector", "Commercial Director - Technical Products LATAM", "Strategic Product Lead - B2B Industrial Solutions", "General Manager - Product Lines (Electrical/Energy)", "VP of Product Management - Manufacturing/Industrial"]	completed		2025-11-25 17:47:59.720433+00	2025-11-25 17:47:59.719361+00	33.34166646003723	3	1
2	candidates/2025/11/Curriculo_1.pdf	CurrículoGuillermo Miguel García ManzoCiudad: ZamoraEstado: Michoac├ínPaís: MéxicoC.P.: 59650Correo electrónico: ggarciama76@gmail.comCelular: 3312945542Experiencia 18 años en Microfinanzas, crédito y cobranzaObjetivo profesionalMi ├írea de especialidadAdministraciónCrédito y cobranzaPlaneación estratégicaExperiencia ProfesionalPresicoGiro: FinancieroPuesto: Gerente regional comercialFecha de entrada: March 2024Fecha de salida: Trabajo actualApertura de la región de Jalisco en 2024, la meta es lograr aperturar 60 coordinaciones de microcréditos; y mantener la cartera en 90%Acceso Financiero mxGiro: SOFOM microcréditosPuesto: Director de operacionesFecha de entrada: January 2023Fecha de salida: December 2023Apertura de 15 rutas de Microcréditos a mujeres en 5 estados (Jalisco, Michoac├ín, Querétaro, Guanajuato y Aguascalientes), con un crecimiento de 14,500 clientes en 11 meses, y un apertura de 5 sucursales de microcréditos a negocios en las mismas sedes; a cargo de 140 colaboradoresFinvivir Sofom ENRGiro: Microcréditos\nPuesto: Director de RecuperaciónFecha de entrada: January 2011Fecha de salida: January 2023Liderar y elaborar la estrategia nacional del departamento de Recuperación de la compañía; trabajando con 5 marcas de Microcréditos actualmente;  seguimientos y control,  de los índices por regiones; desarrollo y formación de los ejecutivos de Recuperación; recuperación de cartera extrajudicial y judicial, seguimiento y gestión de los juicios mercantilesCoincidir Servicios FinancierosGiro:Puesto: Gerente Regional comercialFecha de entrada: April 2009Fecha de salida: January 2011Seguimiento y control de la colocación de créditos ( prospección, venta y an├ílisis) de varias sucursales de la region Michoacan, así como la Recuperación de la cartera generada o en mora; teniendo a cargo 7 sucursalesCréditos Pronegocio Grupo BanorteGiro:Puesto: Gerente de sucursalFecha de entrada: January 2006Fecha de salida: April 2009Líder de sucursal, Zamora; cambaceo, prospección de Créditos para actividades productivas de $3,000 a 30,000; Recuperación de cartera en Mora siendo por año y medio la sucursal 3 del país con los mejores índices de MoraEducaciónUniversitario - Titulado (1995 - 1999)Universidad del Valle de AtemajacMaestría (2001 - 2003)Universidad del Valle de AtemajacMaestría (2014 - 2016)Universidad PanamericanaDiplomado (2017 - 2017)ICAMIIdiomasInglés Intermedio\nHabilidadesDesarrollo de equipos, Negociación y LiderazgoGerencia regional financiero/retailB├ísicoB├ísicoMec├ínica automotrizAdministraciónCarteras de 400 millones de pesosExp en trasporteEdi (electronic data interchange)Experiencia como gerente de crédito y cobranzaseguimiento y controlsegurosdirector comercialoperaciones de créditooperaciones y ventasMi salario aproximado: $48,500.00Dispuesto a reubicarte: Sí	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Intermedio", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "No especificada", "institucion": "Universidad del Valle de Atemajac", "anio_graduacion": "1999"}, {"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad del Valle de Atemajac", "anio_graduacion": "2003"}, {"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad Panamericana", "anio_graduacion": "2016"}, {"nivel": "Diplomado", "carrera": "No especificada", "institucion": "ICAMI", "anio_graduacion": "2017"}], "fortalezas": ["Amplia experiencia (18 a├▒os) en el sector de microfinanzas", "Capacidad demostrada para expansi├│n territorial y apertura de nuevas operaciones", "Experiencia en gesti├│n de equipos grandes (hasta 140 colaboradores)", "Experticia en recuperaci├│n de cartera y reducci├│n de ├¡ndices de mora", "Formaci├│n acad├®mica s├│lida con dos maestr├¡as", "Resultados cuantificables: crecimiento de 14,500 clientes en 11 meses", "Conocimiento profundo del sector de microcr├®ditos a mujeres y negocios", "Experiencia multinivel: desde gerencia de sucursal hasta direcci├│n nacional", "Gesti├│n de carteras de alto volumen (400 millones de pesos)"], "areas_de_mejora": ["Fortalecer nivel de ingl├®s de intermedio a avanzado para mayor competitividad", "Incluir certificaciones espec├¡ficas del sector financiero (riesgo crediticio, finanzas corporativas)", "Detallar los programas espec├¡ficos de las maestr├¡as cursadas", "Agregar m├®tricas espec├¡ficas de ROI y eficiencia operativa", "Incorporar conocimientos en transformaci├│n digital y fintech", "Desarrollar habilidades en an├ílisis de datos avanzado y herramientas anal├¡ticas", "Especificar experiencia con regulaciones financieras (CNBV, Condusef)"], "certificaciones": ["Diplomado ICAMI (2017)"], "datos_personales": {"email": "ggarciama76@gmail.com", "ciudad": "Zamora", "estado": "Michoac├ín", "telefono": "3312945542", "nombre_completo": "Guillermo Miguel Garc├¡a Manzo"}, "experiencia_laboral": [{"logros": ["Meta de apertura de 60 coordinaciones de microcr├®ditos", "Mantener la cartera en 90%"], "puesto": "Gerente Regional Comercial", "empresa": "Presico", "periodo": "Marzo 2024 - Actualidad", "descripcion": "Apertura de la regi├│n de Jalisco en 2024"}, {"logros": ["Apertura de 15 rutas de microcr├®ditos a mujeres en 5 estados (Jalisco, Michoac├ín, Quer├®taro, Guanajuato y Aguascalientes)", "Crecimiento de 14,500 clientes en 11 meses", "Apertura de 5 sucursales de microcr├®ditos a negocios", "Gesti├│n de 140 colaboradores"], "puesto": "Director de Operaciones", "empresa": "Acceso Financiero MX", "periodo": "Enero 2023 - Diciembre 2023", "descripcion": "Direcci├│n de operaciones de microcr├®ditos multi-estado"}, {"logros": ["Trabajo con 5 marcas de microcr├®ditos", "Control de ├¡ndices por regiones", "Desarrollo y formaci├│n de ejecutivos de Recuperaci├│n", "Recuperaci├│n de cartera extrajudicial y judicial", "Seguimiento y gesti├│n de juicios mercantiles"], "puesto": "Director de Recuperaci├│n", "empresa": "Finvivir Sofom ENR", "periodo": "Enero 2011 - Enero 2023", "descripcion": "Liderazgo de la estrategia nacional del departamento de Recuperaci├│n"}, {"logros": ["Gesti├│n de 7 sucursales", "Prospecci├│n, venta y an├ílisis de cr├®ditos", "Recuperaci├│n de cartera generada o en mora"], "puesto": "Gerente Regional Comercial", "empresa": "Coincidir Servicios Financieros", "periodo": "Abril 2009 - Enero 2011", "descripcion": "Seguimiento y control de colocaci├│n de cr├®ditos en regi├│n Michoac├ín"}, {"logros": ["Colocaci├│n de cr├®ditos de $3,000 a $30,000 para actividades productivas", "Sucursal n├║mero 3 del pa├¡s con mejores ├¡ndices de mora durante a├▒o y medio"], "puesto": "Gerente de Sucursal", "empresa": "Cr├®ditos Pronegocio Grupo Banorte", "periodo": "Enero 2006 - Abril 2009", "descripcion": "Liderazgo de sucursal Zamora, especializado en cr├®ditos productivos"}], "habilidades_blandas": ["Liderazgo", "Negociaci├│n", "Desarrollo de equipos", "Gesti├│n de personal"], "resumen_profesional": "Ejecutivo senior con 18 a├▒os de experiencia especializada en microfinanzas, cr├®dito y cobranza. Trayectoria s├│lida en instituciones financieras liderando operaciones regionales y nacionales, con enfoque en microcr├®ditos. Experto en recuperaci├│n de cartera, expansi├│n comercial y gesti├│n de equipos numerosos. Ha demostrado capacidad para aperturar nuevas regiones, gestionar carteras superiores a 400 millones de pesos y liderar equipos de m├ís de 140 colaboradores. Formaci├│n acad├®mica robusta con dos maestr├¡as y experiencia comprobada en optimizaci├│n de ├¡ndices de mora y crecimiento acelerado de clientes.", "habilidades_tecnicas": ["Administraci├│n de cartera de 400 millones de pesos", "Cr├®dito y cobranza", "Planeaci├│n estrat├®gica", "Operaciones de cr├®dito", "Operaciones y ventas", "Seguimiento y control", "EDI (Electronic Data Interchange)", "Gesti├│n de juicios mercantiles", "An├ílisis de cr├®dito"], "posiciones_recomendadas": ["Director General de Microfinanzas", "Director Comercial Nacional - Sector Financiero", "Vicepresidente de Operaciones - SOFOM/Microcr├®ditos", "Director de Expansi├│n y Nuevos Negocios - Instituciones Financieras", "Gerente General Regional - Banca Comercial", "Director de Cr├®dito y Cobranza - Instituciones Financieras", "Consultor Senior en Microfinanzas", "Director de Riesgos y Recuperaci├│n - Sector Financiero", "Country Manager - Fintech de Microcr├®ditos"], "a├▒os_experiencia_total": 18}	Ejecutivo senior con 18 años de experiencia especializada en microfinanzas, crédito y cobranza. Trayectoria sólida en instituciones financieras liderando operaciones regionales y nacionales, con enfoque en microcréditos. Experto en recuperación de cartera, expansión comercial y gestión de equipos numerosos. Ha demostrado capacidad para aperturar nuevas regiones, gestionar carteras superiores a 400 millones de pesos y liderar equipos de m├ís de 140 colaboradores. Formación académica robusta con dos maestrías y experiencia comprobada en optimización de índices de mora y crecimiento acelerado de clientes.	["Amplia experiencia (18 a├▒os) en el sector de microfinanzas", "Capacidad demostrada para expansi├│n territorial y apertura de nuevas operaciones", "Experiencia en gesti├│n de equipos grandes (hasta 140 colaboradores)", "Experticia en recuperaci├│n de cartera y reducci├│n de ├¡ndices de mora", "Formaci├│n acad├®mica s├│lida con dos maestr├¡as", "Resultados cuantificables: crecimiento de 14,500 clientes en 11 meses", "Conocimiento profundo del sector de microcr├®ditos a mujeres y negocios", "Experiencia multinivel: desde gerencia de sucursal hasta direcci├│n nacional", "Gesti├│n de carteras de alto volumen (400 millones de pesos)"]	["Fortalecer nivel de ingl├®s de intermedio a avanzado para mayor competitividad", "Incluir certificaciones espec├¡ficas del sector financiero (riesgo crediticio, finanzas corporativas)", "Detallar los programas espec├¡ficos de las maestr├¡as cursadas", "Agregar m├®tricas espec├¡ficas de ROI y eficiencia operativa", "Incorporar conocimientos en transformaci├│n digital y fintech", "Desarrollar habilidades en an├ílisis de datos avanzado y herramientas anal├¡ticas", "Especificar experiencia con regulaciones financieras (CNBV, Condusef)"]	["Director General de Microfinanzas", "Director Comercial Nacional - Sector Financiero", "Vicepresidente de Operaciones - SOFOM/Microcr├®ditos", "Director de Expansi├│n y Nuevos Negocios - Instituciones Financieras", "Gerente General Regional - Banca Comercial", "Director de Cr├®dito y Cobranza - Instituciones Financieras", "Consultor Senior en Microfinanzas", "Director de Riesgos y Recuperaci├│n - Sector Financiero", "Country Manager - Fintech de Microcr├®ditos"]	completed		2025-11-25 17:48:29.203246+00	2025-11-25 17:48:29.202889+00	29.449921131134033	4	1
3	candidates/2025/11/Curriculum-MarioCruz-1.pdf	Mario Israel Cruz Gonz├ílez  \n \nTeléfono : 4434738028  \nEmail : mario.isr_03@hotmail.com  \nDirección : Benito Muñoz 320 Col . 18 de mayo 58258 , Morelia Mich  \n    \n \nObjetivo     Establecerme en una empresa donde pueda desarrollarme laboralmente colaborando \npara los fines de la misma.  \nAptitudes    Sentido de servicio, facilidad de aprendizaje, facilidad de palabra, actitud positiva, \nresolución  de problemas, trabajo bajo presión y manejo de personal  \n \nEducación  1985 -1991  \nEscuela Primaria ÔÇ£Emiliano ZapataÔÇØ   \nCol. Enrique Ramírez  \nDocumento Certificado  \n \n1991 -1994  \nEsc. Sec. Tec n.99 ÔÇ£Jose Rubén RomeroÔÇØ  \nDocumento Certificado  \n \n1994  -  1997  \nCONALEP  \nCarrera Técnica - Contabilidad  \nConstancia  \n \n1997  -  2000  \nUniversidad Michoacana de San Nicol├ís de Hidalgo  \nPsicología  \n                                                 \nConocimientos  \n  \nÔùÅ Windows  \nÔùÅ Microsoft Word  \nÔùÅ Hojas de C├ílculo: Excel,  \nÔùÅ Internet  \nÔùÅ Outlook  \nÔùÅ Power point  \n\nCapacitaciones  2004  ÔÇ£Cursos de Servicios de Seguridad PatrimonialÔÇØ   (10 hrs.)   Diploma  \n2006  ÔÇ£Cursos de protección empresarial y prevención de accidentesÔÇØ (10 hrs.)      \nDiploma  \n2008  Solución de Conflictos y Relaciones Humanas                           \n2008  Curso de Inteligencia Emocional  \n2008   Curso de Seguridad Industrial  \n2008  ÔÇ£Curso de primeros auxiliosÔÇØ impartido por La empresa Preseq  (8 hrs.)  \nDiploma  \n2008 ÔÇ£Cursos de evacuación e incendiosÔÇØ  impartidos por la empresa Preseq (8 \nhrs.) Diploma  \n2012  ÔÇ£ Curso de manejo de red de Hidrantes y  \nEvacuación de personalÔÇØ (10 hrs.)  \n2012  ÔÇ£ Curso de entrevistas para descubrir cuando una persona miente  \nDuración (3 días) Diploma  \n \nExperiencia \nprofesional                                               Inter -con S.A. de CV.  \nDe Enero 2004 al 2006  \n \nPuesto:  Jefe de servicio  \nPrincipales actividades:  \nÔÇó Responsable de la protección patrimonial zona Bajío  \nÔÇó Manejo de personal  \nCapacitación de oficiales de protección patrimonial en los siguientes puntos:  \n \nÔ£ö Actitud competitiva  \nÔ£ö Trato y atención al cliente  \nÔ£ö Imagen  \nÔ£ö Contratación de personal.  \n \nC.S.E. Corporativo, capacitación y servicios empresariales. S.C. México, D.F.                      \n(Coca Cola)  \n \nAntig├╝edad: de agosto del 2006 a la 2010  \n \nPuesto: Coordinador ÔÇ£BÔÇØ de Protección Patrimonial  \n├ürea de responsabilidad:  \nÔÇó Michoac├ín, Guanajuato Querétaro y parte de Toluca  \nPrincipales actividades:  \nÔ£ö Elaboración de estadísticas y seguimiento de accidentes, laborales, \nvehiculares personales, etcÔǪ  \nÔ£ö Capacitación de personal de seguridad en políticas de Protección \nPatrimonial en los siguientes temas:   \n \n \n \n \nÔùÅ Inducción de a agentes de seguridad  \nÔùÅ Control de accesos  \nÔùÅ B├ísicos de seguridad patrimonial  \nÔùÅ Manejo y resolución de crisis  \nÔùÅ Relaciones humanas  \nÔùÅ Trato y comunicación  \nÔùÅ Como usar tus cinco sentidos para beneficios de la venta  \n \nÔ£ö Platicas de Auto Protección, Cobro Seguro, Protección de Información \nmanejo y resolución de crisis, etc...  \n \nÔ£ö Investigaciones especiales (Robos, asaltos, accidentes etcÔǪ)  \n \n \n        \n                                                   Banco azteca  \n \nAntig├╝edad: de Septiembre del 2013 a la fecha  \n \nPuesto inicial: Ejecutivo de Servicio y Atención al Cliente (tiempo 5 meses)  \nExperiencia laboral:  \nÔ£ö Anfitrión  \nÔ£ö Supervisión de venta cruzada  \nÔ£ö Aclaraciones bancarias  \nÔ£ö Cierre de ventas   \n \nPuesto:  Vendedor especializado en prestamos personales (tiempo 8 Meses)  \nExperiencia laboral:  \nÔ£ö Venta de líneas de crédito  \nÔ£ö Captación  \nÔ£ö Seguros  \n \nPuesto: Subgerente de Servicios Financieros (tiempo 1 año)  \nExperiencia laboral:  \nÔ£ö Manejo de personal  \nÔ£ö Imagen de empleados y sucursal  \nÔ£ö Cierre de Venta y Ventas Cruzadas  \nÔ£ö Monitoreo y seguimiento de caja  \nÔ£ö Captación  \nÔ£ö Seguros  \n \nPuesto:  Gerente de Servicios Financieros  \nSucursal: 1546 Madero  \nÔ£ö Manejo de personal  \nÔ£ö Imagen de empleados y sucursal  \nÔ£ö Cierre de Venta y Ventas Cruzadas  \nÔ£ö Monitoreo y seguimiento de caja  \nÔ£ö Captación  \nÔ£ö Seguros  \nÔ£ö	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}], "educacion": [{"nivel": "Primaria", "carrera": "N/A", "institucion": "Escuela Primaria Emiliano Zapata", "anio_graduacion": "1991"}, {"nivel": "Secundaria", "carrera": "N/A", "institucion": "Esc. Sec. Tec n.99 Jose Rub├®n Romero", "anio_graduacion": "1994"}, {"nivel": "T├®cnico", "carrera": "Contabilidad", "institucion": "CONALEP", "anio_graduacion": "1997"}, {"nivel": "Licenciatura (incompleta)", "carrera": "Psicolog├¡a", "institucion": "Universidad Michoacana de San Nicol├ís de Hidalgo", "anio_graduacion": "2000"}], "fortalezas": ["Amplia experiencia en manejo y capacitaci├│n de personal", "Versatilidad profesional con experiencia en seguridad y sector financiero", "Progresi├│n de carrera demostrable con ascensos continuos", "S├│lidas habilidades en atenci├│n al cliente y ventas", "Experiencia en manejo de crisis y resoluci├│n de conflictos", "M├║ltiples certificaciones en ├íreas de seguridad y desarrollo personal", "Capacidad de trabajo bajo presi├│n", "Habilidades de liderazgo y supervisi├│n de equipos"], "areas_de_mejora": ["Completar estudios universitarios en Psicolog├¡a o ├írea relacionada", "Certificaciones espec├¡ficas del sector financiero (bancario)", "Incorporar conocimientos de idioma ingl├®s", "Actualizar habilidades tecnol├│gicas y herramientas digitales bancarias", "Certificaciones en gesti├│n de proyectos o administraci├│n", "Formaci├│n en marketing digital y estrategias de venta moderna"], "certificaciones": ["Servicios de Seguridad Patrimonial (2004)", "Protecci├│n empresarial y prevenci├│n de accidentes (2006)", "Soluci├│n de Conflictos y Relaciones Humanas (2008)", "Inteligencia Emocional (2008)", "Seguridad Industrial (2008)", "Primeros Auxilios (2008)", "Evacuaci├│n e incendios (2008)", "Manejo de red de Hidrantes y Evacuaci├│n de personal (2012)", "Entrevistas para descubrir cuando una persona miente (2012)"], "datos_personales": {"email": "mario.isr_03@hotmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4434738028", "nombre_completo": "Mario Israel Cruz Gonz├ílez"}, "experiencia_laboral": [{"logros": ["Capacitaci├│n de oficiales en actitud competitiva, trato al cliente e imagen", "Gesti├│n de contrataci├│n de personal", "Supervisi├│n de protecci├│n patrimonial en zona Baj├¡o"], "puesto": "Jefe de servicio", "empresa": "Inter-con S.A. de CV.", "periodo": "Enero 2004 - 2006", "descripcion": "Responsable de la protecci├│n patrimonial zona Baj├¡o con manejo de personal y capacitaci├│n de oficiales"}, {"logros": ["Elaboraci├│n de estad├¡sticas y seguimiento de accidentes laborales y vehiculares", "Capacitaci├│n de personal en pol├¡ticas de protecci├│n patrimonial", "Realizaci├│n de investigaciones especiales (robos, asaltos, accidentes)", "Implementaci├│n de pl├íticas de auto protecci├│n y manejo de crisis"], "puesto": "Coordinador B de Protecci├│n Patrimonial", "empresa": "C.S.E. Corporativo (Coca Cola)", "periodo": "Agosto 2006 - 2010", "descripcion": "Coordinaci├│n de protecci├│n patrimonial en Michoac├ín, Guanajuato, Quer├®taro y parte de Toluca"}, {"logros": ["Supervisi├│n de venta cruzada", "Gesti├│n de aclaraciones bancarias", "Cierre de ventas"], "puesto": "Ejecutivo de Servicio y Atenci├│n al Cliente", "empresa": "Banco Azteca", "periodo": "Septiembre 2013 - Febrero 2014 (5 meses)", "descripcion": "Atenci├│n al cliente, supervisi├│n de venta cruzada y aclaraciones bancarias"}, {"logros": ["Venta de l├¡neas de cr├®dito", "Captaci├│n de clientes", "Venta de seguros"], "puesto": "Vendedor especializado en pr├®stamos personales", "empresa": "Banco Azteca", "periodo": "Febrero 2014 - Octubre 2014 (8 meses)", "descripcion": "Especializaci├│n en venta de l├¡neas de cr├®dito, captaci├│n y seguros"}, {"logros": ["Gesti├│n y supervisi├│n de personal", "Control de imagen de empleados y sucursal", "Cierre de ventas y ventas cruzadas", "Monitoreo y seguimiento de operaciones de caja"], "puesto": "Subgerente de Servicios Financieros", "empresa": "Banco Azteca", "periodo": "Octubre 2014 - Octubre 2015 (1 a├▒o)", "descripcion": "Manejo de personal, imagen de sucursal y operaciones de venta"}, {"logros": ["Manejo completo de personal de sucursal", "Responsable de imagen corporativa", "Gesti├│n de ventas y ventas cruzadas", "Supervisi├│n de operaciones de caja", "Estrategias de captaci├│n y venta de seguros"], "puesto": "Gerente de Servicios Financieros", "empresa": "Banco Azteca", "periodo": "Octubre 2015 - Presente", "descripcion": "Gerencia integral de sucursal 1546 Madero con responsabilidad total de operaciones"}], "habilidades_blandas": ["Sentido de servicio", "Facilidad de aprendizaje", "Facilidad de palabra", "Actitud positiva", "Resoluci├│n de problemas", "Trabajo bajo presi├│n", "Manejo de personal", "Liderazgo", "Capacitaci├│n", "Atenci├│n al cliente", "Comunicaci├│n efectiva", "Manejo de crisis", "Relaciones humanas", "Inteligencia emocional"], "resumen_profesional": "Profesional con m├ís de 19 a├▒os de experiencia en seguridad patrimonial y servicios financieros. Trayectoria consolidada iniciando en protecci├│n patrimonial y coordinaci├│n de seguridad para empresas importantes como Coca Cola, evolucionando exitosamente hacia el sector financiero en Banco Azteca donde ha ascendido desde ejecutivo hasta gerente de servicios financieros. Amplia experiencia en manejo de personal, capacitaci├│n, atenci├│n al cliente y operaciones bancarias. Perfil orientado a resultados con s├│lidas habilidades de liderazgo y servicio al cliente.", "habilidades_tecnicas": ["Windows", "Microsoft Word", "Excel", "Internet", "Outlook", "PowerPoint", "Protecci├│n patrimonial", "Seguridad industrial", "Primeros auxilios", "Manejo de hidrantes", "Evacuaci├│n de personal", "Productos financieros", "Operaciones bancarias"], "posiciones_recomendadas": ["Gerente de Sucursal Bancaria", "Gerente Regional de Servicios Financieros", "Jefe de Operaciones Bancarias", "Coordinador de Seguridad Corporativa", "Gerente de Experiencia al Cliente", "Supervisor de Ventas Financieras", "Consultor en Protecci├│n Patrimonial", "Coordinador de Capacitaci├│n y Desarrollo", "Gerente de Riesgos y Seguridad", "Jefe de Atenci├│n al Cliente en Instituciones Financieras"], "a├▒os_experiencia_total": 19}	Profesional con más de 19 años de experiencia en seguridad patrimonial y servicios financieros. Trayectoria consolidada iniciando en protección patrimonial y coordinación de seguridad para empresas importantes como Coca Cola, evolucionando exitosamente hacia el sector financiero en Banco Azteca donde ha ascendido desde ejecutivo hasta gerente de servicios financieros. Amplia experiencia en manejo de personal, capacitación, atención al cliente y operaciones bancarias. Perfil orientado a resultados con sólidas habilidades de liderazgo y servicio al cliente.	["Amplia experiencia en manejo y capacitaci├│n de personal", "Versatilidad profesional con experiencia en seguridad y sector financiero", "Progresi├│n de carrera demostrable con ascensos continuos", "S├│lidas habilidades en atenci├│n al cliente y ventas", "Experiencia en manejo de crisis y resoluci├│n de conflictos", "M├║ltiples certificaciones en ├íreas de seguridad y desarrollo personal", "Capacidad de trabajo bajo presi├│n", "Habilidades de liderazgo y supervisi├│n de equipos"]	["Completar estudios universitarios en Psicolog├¡a o ├írea relacionada", "Certificaciones espec├¡ficas del sector financiero (bancario)", "Incorporar conocimientos de idioma ingl├®s", "Actualizar habilidades tecnol├│gicas y herramientas digitales bancarias", "Certificaciones en gesti├│n de proyectos o administraci├│n", "Formaci├│n en marketing digital y estrategias de venta moderna"]	["Gerente de Sucursal Bancaria", "Gerente Regional de Servicios Financieros", "Jefe de Operaciones Bancarias", "Coordinador de Seguridad Corporativa", "Gerente de Experiencia al Cliente", "Supervisor de Ventas Financieras", "Consultor en Protecci├│n Patrimonial", "Coordinador de Capacitaci├│n y Desarrollo", "Gerente de Riesgos y Seguridad", "Jefe de Atenci├│n al Cliente en Instituciones Financieras"]	completed		2025-11-25 17:48:58.682231+00	2025-11-25 17:48:58.681227+00	29.46775197982788	5	1
11	candidates/2025/11/CV_JING_2025.pdf	JOEL IV ├üN  \nN├Ü├æEZ GUTI ├ëRREZ  \nLICENCIADO EN MERCADOTECNIA  Teléfono:  (479) 208 2874  \nemail:   ivanunezg@icloud.com   \nCiudad:   León, Guanajuato.  \nLinkedIn:  https://mx.linkedin.com/in/ivanunezg  \n \nRES├ÜMEN PROFESIONAL  \n \nSoy un líder estratégico con experiencia en la gestión de operaciones, ventas, crédito, cobranza y \ncapital humano. A lo l argo de mi carrera, he impulsado el crecimiento y la rentabilidad de diversas \nempresas mediante la optimización de procesos, la creación de equipos de alto rendimiento y la \nimplementación de estrategias innovadoras orientadas a resultados. Tengo un histori al comprobado \nen la mejora de la eficiencia operativa y en el desarrollo de equipos enfocados en el cumplimiento \nde metas comerciales.  \n \nMi enfoque est├í en el crecimiento organizacional, la transformación digital y la innovación de \nmodelos de negocio. Me ap asiona enfrentar desafíos, compartir conocimientos y potenciar el talento \nhumano para generar un impacto positivo y sostenible en las empresas.  \n \nEXPERIENCIA PROFESIONAL  \n \nCREDIEXPRESS    DIRECTOR GENERAL  \nCASA DE EMPE├æO    Septiembre 2024  -  Presente  \n \nComo Director General en Credi Express, mi objetivo es asegurar el crecimiento y la rentabilidad a \ntravés de una gestión estratégica y eficiente. Administro el P&L para garantizar un equilibrio óptimo \nentre ingresos y costos, liderando iniciativas que optimizan la operación y mejoran la experiencia del \ncliente.  \n \nLogros clave:  \n \nÔÇó Implementación de Sistema de Gestión de Calidad:  Introduje un sistema de gestión basado en \nla norma ISO 9001 -2015, lo que nos permitió optimizar los procesos y mejorar la eficiencia \noperativa, resultando en un crecimiento sostenido de la rentabilidad y un notable incremento \nen la cartera de clientes act ivos. \n \nÔÇó Desarrollo y Retención de Talento:  Implementé estrategias para reducir la rotación de personal \nen un 70% en el ├║ltimo trimestre mediante programas de desarrollo profesional, cultura \norganizacional y un enfoque integral en la retención de talento cla ve. \n \nÔÇó Diseño de Esquema de Compensación Variable:  Creé un esquema de compensación basado \nen la rentabilidad de la empresa, incentivando el desempeño y alineando los intereses del \nequipo con los objetivos estratégicos de la organización.  \n \nÔÇó Optimización de la Estructura Operativa:  Llevé a cabo el cierre estratégico de sucursales no \nrentables y redefiní el plan de expansión, asegurando que la presencia en el mercado fuera \nm├ís eficiente y rentable.  \n \nÔÇó Determinación y Monitoreo de KPI's:  Definí e implementé métricas  clave para medir el \ndesempeño de la operación, cambiando la medición de mensual a semanal para tener un \ncontrol m├ís cercano y ├ígil. Este ajuste nos permitió tomar decisiones m├ís r├ípidas, mejorar la \neficiencia y adaptarnos mejor a los cambios del mercado, lo que resultó en un desempeño \nm├ís sólido y consistente.  \n \nPROVIDENT M├ëXICO    GERENTE DIVISIONAL DE OPERACIONES  \nSERVICIOS FINANCIEROS   Marzo 2020  -  Julio 2022  \n \nEn mi rol como Gerente Divisional de Operaciones, mi enfoque estuvo en garantizar la rentabilidad y \nel crecimiento sostenido de la empresa. Administré el P&L, logrando un equilibrio eficiente entre \nventas y cobranza, lo que permitió una optimización de los recursos financieros y operativos.  \n \nLogros clave:  \n \nÔÇó Control de Costos y Eficiencia Op erativa:  Desarrollé e implementé estrategias de control de \ncostos en sucursales, mejorando la eficiencia operativa sin afectar la calidad del servicio, lo \nque contribuyó a la optimización de recursos.  \n \nÔÇó Mejora del Clima Laboral y Retención de Talento:  Implementé planes de retención que \nfortalecieron el clima laboral, mejorando el compromiso del equipo y su desempeño.  \n \nÔÇó Crecimiento y Expansión:  Logramos aumentar la cartera de clientes en m├ís de 1,200 nuevos \nusuarios, abrir nuevas secciones estrat égicas y mejorar la recuperación de cartera en +11.4pp.  \n \nÔÇó Reducción de Rotación de Personal:  Logré una rotación de personal del 0% en 2022, \nconsolidando equipos comprometidos y alineados con los objetivos de la empresa.  \n \n \n \nGRUPO 4NR     DIRECTOR DE OPERACIONES Y NUEVOS NEGOCIOS  \nCOMERCIAL Y SERVICIOS   Septiembre 2015  -  Febrero 2020  \n \nComo Director de Operaciones y Nuevos Negocios, fui responsable de identificar, diseñar y lanzar \nnuevas unidades de negocio. Mi principal objetivo fue asegurar que cada nu eva empresa fuera \nrentable, sostenible y se integrara eficazmente al portafolio de Grupo 4NR.  \n \nLogros clave:  \n \nÔÇó Desarrollo y puesta en marcha de cuatro empresas clave , en diferentes giros:  \n \no Head Hunting y coaching ejecutivo con ventas anuales de $18MDP.  \no Come rcialización de llantas y servicios automotrices, con $79MDP en facturación.  \no Bróker financiero con una cartera generada de $252MDP.  \no Promotoría de seguros con ventas de $26MDP en los primeros 6 meses.  \n \n \n \nFINANCIERA INDEPENDENCIA  COORDINADOR NACIONAL DE CR├ëDITO  \nSERVICIOS FINANCIEROS   Marzo  2002  -  Febrero 20 09 \n \nEn mi rol como Coordinador Nacional de Crédito, fui responsable de dirigir la operación centralizada \nde las ├íreas clave del proceso de crédito, incluyendo An├ílisis Documental, Verificación Telefónic a y \nDictaminación de Verificación Física. Mi objetivo principal fue asegurar que los procesos cumplieran \ncon los est├índares de asertividad, tiempo de respuesta, calidad y productividad.  \n \n \n \nLogros clave:  \n \nÔÇó Optimización de procesos: Implementé mejoras que generaron un ahorro de $1M al mes en \ncostos operativos solo en las ├íreas bajo mi responsabilidad. Esta optimización permitió reducir \nlos tiempos de proceso en un 87%, logrando resolver los créditos en un promedio de solo 5 \nhoras.  \nÔÇó Gestión del equipo y capac itación: Seleccioné y entrené al personal operativo en cada ├írea, \nasegurando un proceso continuo de capacitación que mejoró la eficiencia y el rendimiento \ndel equipo.  \nÔÇó Mejora de la experiencia del cliente: Diseñé guiones y pantallas para las campañas \ntelefó nicas, lo que mejoró la calidad de las interacciones con los clientes y agilizó el proceso \nde aprobación de créditos.  \nÔÇó An├ílisis y toma de decisiones: Generé informes y an├ílisis para identificar tendencias y cargas \nde trabajo, lo que permitió optimizar tiemp os y costos, adem├ís de proponer mejoras en la \nestructura de incentivos y el presupuesto anual.  \nÔÇó Migración operativa: Participé activamente en la creación y migración del modelo operativo \nen Aguascalientes, lo que permitió una expansión eficiente y rentable de las operaciones.  \n \n \nEXPERIENCIA ADICIONAL  \n \nÔÇó Invercap Afore SA de CV  ÔÇó Gerente de Ventas (2014 - 2015)  \nÔÇó Consupago SA de CV SFOL  ÔÇó Gerente Regional de Ventas (2010 - 2014)  \nÔÇó Prime Equity Solutions, Inc.  (Fresno, CA. US) ÔÇó Gerente General (2009 - 2010)  \nÔÇó BanCrecer SA de CV  ÔÇó Cajero Principal (2001 - 2002)  \nÔÇó Operadora de Espect├ículos y Atracciones Turísticas SA de CV  ÔÇó Cajero (2000 - 2001)  \nÔÇó F├íbricas de Francia (DILISA SA de CV)  ÔÇó Cajero  -  Vendedor (1999 - 2000)  \n \n \nCONSULTORIA Y DESARROLLO DE NEGOCIOS  \n \nCon experiencia en consultoría estratégica, he trabajado en el diseño, fortalecimiento y expansión \nde microfinancieras y equipos comerciales, desarrollando e implementando estrategias clave para \nmejorar ventas, cobr anza y operaciones. Mi enfoque ha sido consolidar modelos de negocio \nsostenibles y rentables, siempre con la mira puesta  en el crecimiento y la rentabilidad.  \n \nLogros clave:  \n \nÔÇó Desarrollo de productos financieros:  Diseñé e implementé productos financieros inn ovadores, \ncomo créditos PYME y financiamiento con garantía hipotecaria, adaptados a las necesidades \ndel mercado.   \n \nÔÇó Estrategias operativas:  Creé y estructuré modelos operativos eficientes para instituciones \nfinancieras en expansión, mejorando la productividad y reduciendo costos.   \n \nÔÇó Posicionamiento de entidad financiera:  Logré posicionar una nueva entidad financiera en el \nmercado, alcanzando u na cartera de 1,000 clientes activos y una colocación superior a \n$3.5MDP en su primer año.  \n \nÔÇó Capacitación de equipos:  Diseñé y lideré programas de capacitación y desarrollo de equipos \ncomerciales y de cobranza, impulsando la productividad y rentabilidad.  \n \n \nFORMACI├ôN ACAD├ëMICA  \n \nLICENCIATURA EN MERCADOTECNIA  \nUNIVERSIDAD DE LEON (2001  -  2006)  \n \nDIPLOMADO EN DESARROLLO DE HABILIDADES GERENCIALES  \nHARVARD BUSINESS SCHOOL (2005)  \n \nDIPLOMADO EN GESTI├ôN ESTRAT├ëGICA EMPRESARIAL  \nUVEG (2023)  \n \nSOFTWARE  \nÔÇó Paquetería Office   \nÔÇó Diseño WEB   \nÔÇó CRM   \nÔÇó ERP  \n \nIDIOMAS  \nÔÇó Inglés (lectura 80%, escritura 60%, escucha 60%, hablado 30%).  \n \nCOMPETENCIAS  \nÔÇó Liderazgo   \nÔÇó Comunicación efectiva  \nÔÇó Toma de decisiones estratégicas  \nÔÇó Orientación a resultados  \nÔÇó Proactividad  \nÔÇó Tolerancia a la frustración	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Intermedio (lectura 80%, escritura 60%, escucha 60%, hablado 30%)", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Mercadotecnia", "institucion": "Universidad de Le├│n", "anio_graduacion": "2006"}, {"nivel": "Diplomado", "carrera": "Desarrollo de Habilidades Gerenciales", "institucion": "Harvard Business School", "anio_graduacion": "2005"}, {"nivel": "Diplomado", "carrera": "Gesti├│n Estrat├®gica Empresarial", "institucion": "UVEG", "anio_graduacion": "2023"}], "fortalezas": ["Amplia experiencia en direcci├│n general y gesti├│n estrat├®gica de negocios", "Historial comprobado en el desarrollo y lanzamiento exitoso de nuevas unidades de negocio", "Excelentes resultados en optimizaci├│n de costos y mejora de rentabilidad", "Capacidad demostrada para reducir rotaci├│n de personal y mejorar clima laboral", "Experiencia s├│lida en el sector financiero y servicios", "Habilidad para implementar sistemas de gesti├│n de calidad y procesos", "Enfoque orientado a resultados con m├®tricas cuantificables", "Liderazgo transformacional y desarrollo de equipos de alto rendimiento", "Versatilidad para trabajar en diferentes industrias y modelos de negocio", "Experiencia internacional (Estados Unidos)"], "areas_de_mejora": ["Nivel de ingl├®s hablado (30%) limita oportunidades en empresas multinacionales", "Podr├¡a beneficiarse de certificaciones internacionales en gesti├│n de proyectos (PMP, Six Sigma)", "Actualizaci├│n en herramientas digitales y tecnolog├¡as emergentes (IA, Big Data, Analytics avanzado)", "Certificaciones espec├¡ficas del sector financiero podr├¡an fortalecer perfil", "Desarrollo de habilidades en transformaci├│n digital y tecnolog├¡as fintech", "Experiencia documentada en mercados internacionales es limitada", "Podr├¡a complementar con MBA o posgrado en administraci├│n o finanzas"], "certificaciones": ["Diplomado en Desarrollo de Habilidades Gerenciales - Harvard Business School (2005)", "Diplomado en Gesti├│n Estrat├®gica Empresarial - UVEG (2023)"], "datos_personales": {"email": "ivanunezg@icloud.com", "ciudad": "Le├│n", "estado": "Guanajuato", "telefono": "(479) 208 2874", "nombre_completo": "Joel Iv├ín N├║├▒ez Guti├®rrez"}, "experiencia_laboral": [{"logros": ["Implementaci├│n de Sistema de Gesti├│n de Calidad basado en ISO 9001-2015", "Reducci├│n de rotaci├│n de personal en 70% en el ├║ltimo trimestre", "Dise├▒o de esquema de compensaci├│n variable basado en rentabilidad", "Optimizaci├│n de estructura operativa con cierre estrat├®gico de sucursales no rentables", "Implementaci├│n de KPI's con monitoreo semanal para control m├ís ├ígil"], "puesto": "Director General", "empresa": "Crediexpress (Casa de Empe├▒o)", "periodo": "Septiembre 2024 - Presente", "descripcion": "Gesti├│n estrat├®gica del crecimiento y rentabilidad de la empresa, administraci├│n del P&L, optimizaci├│n de operaciones y mejora de la experiencia del cliente"}, {"logros": ["Desarrollo e implementaci├│n de estrategias de control de costos en sucursales", "Implementaci├│n de planes de retenci├│n que fortalecieron el clima laboral", "Aumento de cartera de m├ís de 1,200 nuevos clientes", "Mejora de recuperaci├│n de cartera en +11.4pp", "Logro de rotaci├│n de personal del 0% en 2022"], "puesto": "Gerente Divisional de Operaciones", "empresa": "Provident M├®xico (Servicios Financieros)", "periodo": "Marzo 2020 - Julio 2022", "descripcion": "Gesti├│n de rentabilidad y crecimiento sostenido, administraci├│n de P&L, optimizaci├│n del balance entre ventas y cobranza"}, {"logros": ["Desarrollo de empresa de Head Hunting y coaching ejecutivo con ventas anuales de $18MDP", "Lanzamiento de comercializaci├│n de llantas y servicios automotrices con $79MDP en facturaci├│n", "Creaci├│n de br├│ker financiero con cartera generada de $252MDP", "Desarrollo de promotor├¡a de seguros con ventas de $26MDP en primeros 6 meses"], "puesto": "Director de Operaciones y Nuevos Negocios", "empresa": "Grupo 4NR (Comercial y Servicios)", "periodo": "Septiembre 2015 - Febrero 2020", "descripcion": "Identificaci├│n, dise├▒o y lanzamiento de nuevas unidades de negocio rentables y sostenibles"}, {"logros": ["Generaci├│n de ahorro de $1M mensual en costos operativos", "Reducci├│n de tiempos de proceso en 87%, resolviendo cr├®ditos en promedio de 5 horas", "Selecci├│n y entrenamiento de personal operativo", "Dise├▒o de guiones y pantallas para campa├▒as telef├│nicas mejorando experiencia del cliente", "Participaci├│n en creaci├│n y migraci├│n del modelo operativo en Aguascalientes"], "puesto": "Coordinador Nacional de Cr├®dito", "empresa": "Financiera Independencia (Servicios Financieros)", "periodo": "Marzo 2002 - Febrero 2009", "descripcion": "Direcci├│n de operaci├│n centralizada de ├íreas de cr├®dito incluyendo An├ílisis Documental, Verificaci├│n Telef├│nica y Dictaminaci├│n de Verificaci├│n F├¡sica"}, {"logros": [], "puesto": "Gerente de Ventas", "empresa": "Invercap Afore SA de CV", "periodo": "2014 - 2015", "descripcion": "Gesti├│n de ventas y equipos comerciales"}, {"logros": [], "puesto": "Gerente Regional de Ventas", "empresa": "Consupago SA de CV SFOL", "periodo": "2010 - 2014", "descripcion": "Gesti├│n regional de ventas"}, {"logros": [], "puesto": "Gerente General", "empresa": "Prime Equity Solutions, Inc. (Fresno, CA. US)", "periodo": "2009 - 2010", "descripcion": "Gesti├│n general de operaciones"}, {"logros": [], "puesto": "Cajero Principal", "empresa": "BanCrecer SA de CV", "periodo": "2001 - 2002", "descripcion": "Operaciones de caja"}, {"logros": [], "puesto": "Cajero", "empresa": "Operadora de Espect├ículos y Atracciones Tur├¡sticas SA de CV", "periodo": "2000 - 2001", "descripcion": "Operaciones de caja"}, {"logros": [], "puesto": "Cajero - Vendedor", "empresa": "F├íbricas de Francia (DILISA SA de CV)", "periodo": "1999 - 2000", "descripcion": "Operaciones de caja y ventas"}], "habilidades_blandas": ["Liderazgo", "Comunicaci├│n efectiva", "Toma de decisiones estrat├®gicas", "Orientaci├│n a resultados", "Proactividad", "Tolerancia a la frustraci├│n", "Gesti├│n de equipos de alto rendimiento", "Desarrollo de talento", "Capacitaci├│n y coaching", "Pensamiento estrat├®gico", "Innovaci├│n", "Adaptabilidad", "Resoluci├│n de problemas"], "resumen_profesional": "L├¡der estrat├®gico con 25 a├▒os de experiencia en gesti├│n de operaciones, desarrollo de negocios y servicios financieros. Experto en administraci├│n de P&L, optimizaci├│n de procesos y creaci├│n de equipos de alto rendimiento. Historial comprobado en el lanzamiento de nuevas unidades de negocio rentables, implementaci├│n de sistemas de gesti├│n de calidad y reducci├│n significativa de costos operativos. Especialista en transformaci├│n organizacional, con enfoque en crecimiento sostenible, innovaci├│n de modelos de negocio y desarrollo de talento humano. Ha generado resultados impactantes incluyendo carteras superiores a $250MDP, ahorros mensuales de $1M y reducci├│n de rotaci├│n de personal hasta 70%.", "habilidades_tecnicas": ["Gesti├│n de P&L", "Administraci├│n de operaciones", "Implementaci├│n de sistemas de calidad ISO 9001-2015", "An├ílisis financiero", "Gesti├│n de cr├®dito y cobranza", "Dise├▒o de KPI's y m├®tricas", "Control de costos", "Desarrollo de productos financieros", "Paqueter├¡a Office", "Dise├▒o WEB", "CRM", "ERP", "Desarrollo de modelos de negocio", "Expansi├│n y apertura de sucursales", "Optimizaci├│n de procesos", "An├ílisis de datos y reporting"], "posiciones_recomendadas": ["Director General / CEO - Empresas PyME en crecimiento", "Director de Operaciones (COO) - Sector financiero o servicios", "Director de Nuevos Negocios - Grupos corporativos diversificados", "Gerente General - Instituciones financieras (microfinancieras, casas de empe├▒o, SOFOMs)", "Director Comercial - Empresas de servicios financieros", "Consultor Estrat├®gico Senior - Desarrollo de negocios y optimizaci├│n operativa", "VP de Operaciones - Empresas de servicios con m├║ltiples sucursales", "Director de Expansi├│n y Franquicias - Sector retail o servicios", "Country Manager - Empresas financieras en expansi├│n regional", "Director de Transformaci├│n Organizacional - Empresas en reestructuraci├│n"], "a├▒os_experiencia_total": 25}	Líder estratégico con 25 años de experiencia en gestión de operaciones, desarrollo de negocios y servicios financieros. Experto en administración de P&L, optimización de procesos y creación de equipos de alto rendimiento. Historial comprobado en el lanzamiento de nuevas unidades de negocio rentables, implementación de sistemas de gestión de calidad y reducción significativa de costos operativos. Especialista en transformación organizacional, con enfoque en crecimiento sostenible, innovación de modelos de negocio y desarrollo de talento humano. Ha generado resultados impactantes incluyendo carteras superiores a $250MDP, ahorros mensuales de $1M y reducción de rotación de personal hasta 70%.	["Amplia experiencia en direcci├│n general y gesti├│n estrat├®gica de negocios", "Historial comprobado en el desarrollo y lanzamiento exitoso de nuevas unidades de negocio", "Excelentes resultados en optimizaci├│n de costos y mejora de rentabilidad", "Capacidad demostrada para reducir rotaci├│n de personal y mejorar clima laboral", "Experiencia s├│lida en el sector financiero y servicios", "Habilidad para implementar sistemas de gesti├│n de calidad y procesos", "Enfoque orientado a resultados con m├®tricas cuantificables", "Liderazgo transformacional y desarrollo de equipos de alto rendimiento", "Versatilidad para trabajar en diferentes industrias y modelos de negocio", "Experiencia internacional (Estados Unidos)"]	["Nivel de ingl├®s hablado (30%) limita oportunidades en empresas multinacionales", "Podr├¡a beneficiarse de certificaciones internacionales en gesti├│n de proyectos (PMP, Six Sigma)", "Actualizaci├│n en herramientas digitales y tecnolog├¡as emergentes (IA, Big Data, Analytics avanzado)", "Certificaciones espec├¡ficas del sector financiero podr├¡an fortalecer perfil", "Desarrollo de habilidades en transformaci├│n digital y tecnolog├¡as fintech", "Experiencia documentada en mercados internacionales es limitada", "Podr├¡a complementar con MBA o posgrado en administraci├│n o finanzas"]	["Director General / CEO - Empresas PyME en crecimiento", "Director de Operaciones (COO) - Sector financiero o servicios", "Director de Nuevos Negocios - Grupos corporativos diversificados", "Gerente General - Instituciones financieras (microfinancieras, casas de empe├▒o, SOFOMs)", "Director Comercial - Empresas de servicios financieros", "Consultor Estrat├®gico Senior - Desarrollo de negocios y optimizaci├│n operativa", "VP de Operaciones - Empresas de servicios con m├║ltiples sucursales", "Director de Expansi├│n y Franquicias - Sector retail o servicios", "Country Manager - Empresas financieras en expansi├│n regional", "Director de Transformaci├│n Organizacional - Empresas en reestructuraci├│n"]	completed		2025-11-26 23:26:37.56272+00	2025-11-26 23:26:37.561719+00	40.187095642089844	12	7
4	candidates/2025/11/Curriculum--LMND.pdf	1  \n Curriculum Vitae de Luis Mauricio \nNava Díaz  \n \n \nDatos Personales  \nFecha de Nacimiento: 27 de octubre de 1982  \nNacionalidad: Mexicana  \nEstado civil: Casado  Datos de contacto  \nTel. Particular: 4433113149  \nEmail: lumanadi@hotmail.com  \n Experiencia  profesional   \n \n2018 -2021  Banorte  -  Banco Mercantil del Norte  \nCargo:   Director de sucursal.  \n  Función:   Colocación de productos financieros, administración de personal y unidad de negocios, prospección \nde nuevos clientes, desarrollo de clientes actuales, seguimiento y gestión de cartera vencida, cierre \nde ventas propias y de ejecutivos a cargo, an├ílisis de crédito a empresas y personas físicas.  \n  \n2012 -2018  Banorte  -  Banco Mercantil del Norte  \nCargo:   Gerente Personas Físicas Regional  \nFunción:  Seguimiento de colocación de crédito a sucursales (nomina, auto, hipotecario y tdc ), seguimiento de  \nsaldos en captación e inversiones de cuentas personas físicas, realización de estrategias para la  \n colocación de créditos, implementación de equipo ÔÇ£fuerza especializada de ventasÔÇØ     \n capacitación a sucursales de cambios normativos y de productos, generar relaciones comerciales  \n   con agencias de autos, desarrolladores hipotecarios, empresas con servicio de nómina Banorte.  \n \n2011 -2012  Banorte  -  Banco Mercantil del Norte  \nCargo:   Ejecutivo Banca Digital  \nFunción:  Prospección de clientes externos, desarrollo de clientes actuales para la colocación de productos \ndigitales, seguimiento de colocación de sucursales a nivel regional, cierre de ventas en compañía \nde sucursales, capacitación a sucursales en actualización de  productos y normativa.  \n2010 - -2011 Banorte  -  Banco Mercantil del Norte  \nCargo: Analista Banca Digital  \nFunción:  Elaboración de contratos, seguimiento de colocación de productos digitales (TPV, \nnomina, concentradoras de pago, cajeros autom├íticos).  \n2007  -2009  Banorte  -  Banco Mercantil del Norte . \nCargo:   Cajero de Mixto - Servicios  \nFunción:  Atención  directa  al cliente  en caja , administración de chequera , colocación productos \nfinancieros.  \n2007  -2007  Ajemex S.A de C.V  \nCargo:   Ejecutivo de ventas  \n Función: Prospección de clientes mayoristas, levantamiento de pedidos, seguimiento de \nentrega  \n \n \n \n \n   \n2  \n Formación Académica   \n \n \n2001 - 2005  Licenciatura en Mercadotecnia (titulado)  \nUniversidad La Salle Morelia  \n \n \n \n  Otros cursos y seminarios  recibidos   \n \n2020  Formando nuevos lideres  \n \n2020  Curso ÔÇ£Introducción a la Ley Federal de Protección de Datos Personales en Posesión de         \nlos      Particulares  \n \n2020               Curso de  prevención de  lavado de Dinero 5.1  \n \n \n2018                An├ílisis y riesgos  de Crédito  \n      \n \n 2019  Figura 1 - Certificación de la AMIB  - por la Bolsa Mexicana de Valores  \n \n \n  \n \n  Inform├ítica   \n \nWindows, MS Office (Word, Excel, Power Point, Outlook),  \nSistemaÔÇÖs Operativos (CREA, APOLO, DIANA, ALTAMIRA)  \n \n \n \n \n \n \n \n \n \n \nLuis Mauricio Nava Díaz	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Mercadotecnia", "institucion": "Universidad La Salle Morelia", "anio_graduacion": "2005"}], "fortalezas": ["Amplia experiencia en el sector bancario (14 a├▒os en Banorte)", "Progresi├│n de carrera consistente desde posiciones operativas hasta direcci├│n", "Conocimiento integral de productos financieros (cr├®ditos, captaci├│n, inversiones, banca digital)", "Certificaci├│n AMIB vigente que valida conocimientos del mercado de valores", "Experiencia en gesti├│n de equipos y desarrollo de talento", "Habilidad para crear y mantener relaciones comerciales estrat├®gicas", "Capacidad demostrada en implementaci├│n de estrategias comerciales", "Conocimiento profundo de normativa bancaria y prevenci├│n de lavado de dinero", "Formaci├│n profesional en mercadotecnia que complementa su perfil comercial"], "areas_de_mejora": ["Incorporar certificaciones adicionales en gesti├│n de proyectos o metodolog├¡as ├ígiles", "Desarrollar habilidades en idioma ingl├®s para ampliar oportunidades en banca corporativa o internacional", "Actualizar conocimientos en transformaci├│n digital y fintech", "Obtener formaci├│n formal en alta direcci├│n (MBA o especializaci├│n ejecutiva)", "Incluir indicadores cuantitativos de logros (porcentajes de crecimiento, metas alcanzadas)", "Ampliar experiencia en banca empresarial o corporativa", "Desarrollar conocimientos en an├ílisis de datos y business intelligence"], "certificaciones": ["Certificaci├│n Figura 1 - AMIB (Asociaci├│n Mexicana de Intermediarios Burs├ítiles) - Bolsa Mexicana de Valores (2019)", "Curso Introducci├│n a la Ley Federal de Protecci├│n de Datos Personales en Posesi├│n de los Particulares (2020)", "Curso de Prevenci├│n de Lavado de Dinero 5.1 (2020)", "An├ílisis y Riesgos de Cr├®dito (2018)", "Formando Nuevos L├¡deres (2020)"], "datos_personales": {"email": "lumanadi@hotmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4433113149", "nombre_completo": "Luis Mauricio Nava D├¡az"}, "experiencia_laboral": [{"logros": ["Cierre de ventas propias y de ejecutivos a cargo", "An├ílisis de cr├®dito a empresas y personas f├¡sicas", "Gesti├│n integral de unidad de negocios"], "puesto": "Director de Sucursal", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2018-2021", "descripcion": "Colocaci├│n de productos financieros, administraci├│n de personal y unidad de negocios, prospecci├│n de nuevos clientes, desarrollo de clientes actuales, seguimiento y gesti├│n de cartera vencida"}, {"logros": ["Implementaci├│n de equipo 'fuerza especializada de ventas'", "Capacitaci├│n a sucursales de cambios normativos y de productos", "Generaci├│n de relaciones comerciales con agencias de autos, desarrolladores hipotecarios y empresas con servicio de n├│mina"], "puesto": "Gerente Personas F├¡sicas Regional", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2012-2018", "descripcion": "Seguimiento de colocaci├│n de cr├®dito a sucursales (n├│mina, auto, hipotecario y TDC), seguimiento de saldos en captaci├│n e inversiones de cuentas personas f├¡sicas"}, {"logros": ["Seguimiento de colocaci├│n de sucursales a nivel regional", "Cierre de ventas en compa├▒├¡a de sucursales", "Capacitaci├│n a sucursales en actualizaci├│n de productos y normativa"], "puesto": "Ejecutivo Banca Digital", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2011-2012", "descripcion": "Prospecci├│n de clientes externos, desarrollo de clientes actuales para la colocaci├│n de productos digitales"}, {"logros": ["Gesti├│n eficiente de contratos digitales", "Seguimiento de m├║ltiples productos digitales"], "puesto": "Analista Banca Digital", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2010-2011", "descripcion": "Elaboraci├│n de contratos, seguimiento de colocaci├│n de productos digitales (TPV, n├│mina, concentradoras de pago, cajeros autom├íticos)"}, {"logros": ["Atenci├│n al cliente de calidad", "Venta cruzada de productos financieros"], "puesto": "Cajero Mixto - Servicios", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2007-2009", "descripcion": "Atenci├│n directa al cliente en caja, administraci├│n de chequera, colocaci├│n productos financieros"}, {"logros": ["Desarrollo de cartera de clientes mayoristas"], "puesto": "Ejecutivo de Ventas", "empresa": "Ajemex S.A de C.V", "periodo": "2007-2007", "descripcion": "Prospecci├│n de clientes mayoristas, levantamiento de pedidos, seguimiento de entrega"}], "habilidades_blandas": ["Liderazgo", "Gesti├│n de equipos", "Prospecci├│n comercial", "Negociaci├│n", "Desarrollo de relaciones comerciales", "Capacitaci├│n y formaci├│n", "Atenci├│n al cliente", "Cierre de ventas", "Implementaci├│n de estrategias comerciales"], "resumen_profesional": "Profesional del sector bancario con 14 a├▒os de experiencia progresiva en Banorte, especializado en gesti├│n de sucursales, colocaci├│n de productos financieros y administraci├│n de equipos comerciales. Trayectoria destacada desde posiciones operativas hasta nivel directivo, con fuerte orientaci├│n a resultados comerciales. Experto en an├ílisis crediticio, desarrollo de clientes personas f├¡sicas, y productos digitales bancarios. Certificado por la AMIB y con formaci├│n continua en normativa financiera y liderazgo.", "habilidades_tecnicas": ["Windows", "MS Office (Word, Excel, Power Point, Outlook)", "Sistemas operativos bancarios (CREA, APOLO, DIANA, ALTAMIRA)", "An├ílisis de cr├®dito", "Colocaci├│n de productos financieros", "Gesti├│n de cartera vencida", "Productos digitales bancarios"], "posiciones_recomendadas": ["Director Regional de Sucursales", "Director Comercial de Banca Personas", "Gerente de Divisi├│n Territorial", "Director de Banca Digital", "Subdirector de Red de Sucursales", "Director de Desarrollo Comercial", "Gerente de Regi├│n Banca Minorista", "Director de Experiencia del Cliente en Banca", "Consultor Senior en Estrategia Bancaria", "Director de Ventas Institucionales"], "a├▒os_experiencia_total": 14}	Profesional del sector bancario con 14 años de experiencia progresiva en Banorte, especializado en gestión de sucursales, colocación de productos financieros y administración de equipos comerciales. Trayectoria destacada desde posiciones operativas hasta nivel directivo, con fuerte orientación a resultados comerciales. Experto en análisis crediticio, desarrollo de clientes personas físicas, y productos digitales bancarios. Certificado por la AMIB y con formación continua en normativa financiera y liderazgo.	["Amplia experiencia en el sector bancario (14 a├▒os en Banorte)", "Progresi├│n de carrera consistente desde posiciones operativas hasta direcci├│n", "Conocimiento integral de productos financieros (cr├®ditos, captaci├│n, inversiones, banca digital)", "Certificaci├│n AMIB vigente que valida conocimientos del mercado de valores", "Experiencia en gesti├│n de equipos y desarrollo de talento", "Habilidad para crear y mantener relaciones comerciales estrat├®gicas", "Capacidad demostrada en implementaci├│n de estrategias comerciales", "Conocimiento profundo de normativa bancaria y prevenci├│n de lavado de dinero", "Formaci├│n profesional en mercadotecnia que complementa su perfil comercial"]	["Incorporar certificaciones adicionales en gesti├│n de proyectos o metodolog├¡as ├ígiles", "Desarrollar habilidades en idioma ingl├®s para ampliar oportunidades en banca corporativa o internacional", "Actualizar conocimientos en transformaci├│n digital y fintech", "Obtener formaci├│n formal en alta direcci├│n (MBA o especializaci├│n ejecutiva)", "Incluir indicadores cuantitativos de logros (porcentajes de crecimiento, metas alcanzadas)", "Ampliar experiencia en banca empresarial o corporativa", "Desarrollar conocimientos en an├ílisis de datos y business intelligence"]	["Director Regional de Sucursales", "Director Comercial de Banca Personas", "Gerente de Divisi├│n Territorial", "Director de Banca Digital", "Subdirector de Red de Sucursales", "Director de Desarrollo Comercial", "Gerente de Regi├│n Banca Minorista", "Director de Experiencia del Cliente en Banca", "Consultor Senior en Estrategia Bancaria", "Director de Ventas Institucionales"]	completed		2025-11-25 17:53:28.578839+00	2025-11-25 17:53:28.578052+00	27.08855414390564	6	7
5	candidates/2025/11/Curriculum-Sonia-Mtz---ok.pdf	SONIA  MARTINEZ  HERNANDEZ  \nHacienda  del Calvario  # 197.  Fraccionamiento  Real  de la Mina,  Morelia  Michoac├ín,  C.P.58332  \nsonic_mh@hotmail.com . Cel. 55 4378 -9139  \n \nGerente de Marketing con m├ís de 10 años de experiencia en la gestión y desarrollo de marcas \nreconocidas a nivel nacional e internacional. Experta en la creación de estrategias de marketing \nintegrales de comunicación interna y externa, así como desarrollo de campañas publicitarias y \ngestión de productos. Poseo una sólida trayectoria en la optimización de la experiencia del cliente, \nsiempre orientado a la consecución de resultados medibles y sostenibles.  \n \nCompetencias  \nEstrategia  de marca:  Capacidad  para  desarrollar  y ejecutar  estrategias  de marca  efectivas  alineadas \na los objetivos de la empresa con las necesidades del mercado.  \nDesarrollo  de Campañas  de comunicación  y publicitarias:  Experiencia  en la creación, \nimplementación y an├ílisis de campañas publicitarias y de comunicación.  \nActivaciones  BTL:  Habilidad  en la planificación  y ejecución  de activaciones  Below  the Line,  que \ngeneren un alto impacto y engagement con el p├║blico objetivo.  \nGestión de productos: Experiencia en el ciclo completo de vida del producto, categoría o marca,  \ndesde la concepción hasta el lanzamiento y la gestión post -venta.  \nInnovación  y Creatividad : Capacidad  para  pensar  de manera  innovadora  y creativa  para  desarrollar \ncampañas y soluciones de marketing que destaquen en el mercado.  \nGestión de Presupuestos: Experiencia en la gestión y optimización de presupuestos de marketing \npara maximizar el retorno de inversión.  \nLiderazgo  y Gestión  de Equipos:  Habilidades  para  liderar  y motivar  equipos  multidisciplinarios, \nfomentando un ambiente de trabajo colaborativo y orientado a resultados.  \nComunicación  y Negociación:  Fuertes  habilidades  de comunicación y  negociación  para  gestionar \nrelaciones con proveedores, agencias y otros stakeholders clave.  \n \nFormación  Académica  \nLicenciada  en Mercadotecnia  titulada  y con cédula  profesional  por la U de G Universidad  de \nGuadalajara. CUCEA Centro Universitario  de Ciencias  Económico  Administrativas.  \nIdiomas:  Inglés  avanzado  PROULEX  Programa  Universitario  de Lenguas  Extranjeras  de la U de G. \nProgramas:  ORACLE  / MS Office/SAP.  \n\nEmpleo  Actual  Morelia  Michoac├ín  \nSeptiembre  2024 - A la fecha . C a p i l l a s S e ñ o r i a l e s . Gerente  Jr de  Marketing  \nActividades:  \nÔÇó Desarrollo  del plan  de marketing  para  las marcas  corporativas  \nÔÇó Desarrollo  de estrategias  de comunicación  interna  para  colaboradores  y vendedores  \nÔÇó Lanzamientos  de nuevos  productos  y servicios  \nÔÇó Definición  de portafolio  de productos  \nÔÇó Gestión de presupuesto  \nDesarrollo  \nJunio  2022 -Septiembre  2024 . C a p i l l a s S e ñ o r i a l e s . Coordinadora  de Marketing para  Morelia  \ny Tapachula  \nActividades:  \nÔÇó Desarrollo  y ejecución  de las actividades  de marketing  de las sede s Morelia y Tapachula, \npremiaciones , viajes  para  la fuerza  de ventas , eventos  para  clientes  externos . \nÔÇó Negociación  de espacios  para  prospección  y trato con proveedores  \nÔÇó Construcción  de relaciones  sólidas  con instituciones  gubernamentales,  culturales,  medios  de \ncomunicación, organizaciones, asociaciones etc.  \nÔÇó Gestión  de presupuesto  \nÔÇó Auditorías  de imagen  y an├ílisis  de competencia  \n \nFebrero  2022 . Universidad  Montrer.  Profesor  de Licenciaturas  SDM  \nMaterias:  \nInvestigación de mercados I \nInvestigación  de mercados  II \nMercadotecnia  Digital  \n \nMarzo  2020  INESCI.  Instituto  de Cosmetología  y Cosmiatría.  Profesor  a nivel  Licenciatura   \nMaterias:  \nMarketing  de productos  y servicios. \nAdministración B├ísica.  \nPlan  de negocios.  \n \nExperiencia  Laboral  Anterior  Ciudad  de México  \nTrabajé 11 años en la empresa colombiana Carvajal Educación fabricante de los productos \nescolares  (cuadernos, colores, mochilas  etc.) de  las marcas  Norma,  Jean  Book,  Kiut entre  otras.  \n \nDirigiendo  y participando  con éxito  en diferentes  equipos  de trabajo  y proyectos  del ├írea  de \nMarketing.  \n \nLogrando  así contribuir  sustancialmente al  crecimiento en el reconocimiento y la participación del \nmercado de las diferentes marcas a nivel nacional.  \nEnero  2017 - Abril  2019  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  DE TRADE  MARKETING . \n \nGESTION  DE TRADE  PARA  CANALES  MODERNO  Y TRADICONAL.  Objetivo  Incrementar  las ventas  a través \nde estrategias de Merchandising y Category Management, en diferentes canales comerciales y puntos \nde venta. Logrando ser Stationary Category Manager de Soriana.  \nDesarrollo del punto de venta con material POP y negociaciones para su colocación en diferentes \ncadenas  comerciales  con el objetivo  de incrementar  los indicadores  de Sell in y Sell Out,  contribuyendo \nal posicionamiento y top of mind de la marca.  \nAdministración y gestión de un presupuesto anual superior a los 20 millones de pesos optimizando \nrecursos  para  maximizar  el retorno  de inversión  y alcanzar  los objetivos  estratégicos  de cada  marca  del \nportafolio. Reporte directo  2 analistas de TMKT, 1 analista de categoría, 1 asistente  \n \nEnero  2015 -Enero  2017:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  DE MARCAS  JUVENILES  \n \nGESTION INTEGRAL DE LAS MARCAS JUVENILES. Objetivo Asegurar el desarrollo y crecimiento de \nmarcas como Jean Book, Kiut, Ferrari principalmente, adem├ís del resto de marcas juveniles del \nportafolio. Desarrollo de producto, Negociaciones con licencias, seguimiento a mínimos \ngarantizados, Royalty Reports, Investigación de mercados, Promociones,  Campañas publicitarias. \nReporte directo 1 asistente  \n \nEnero  2012 -Enero  2015:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  DE CATEGOR├ìA . \nGESTION  INTEGRAL  DE LAS CATEGOR├ìAS  DE IMPORTADOS.  MOCHILAS,  LONCHERAS,  ESTUCHES,  \nSUPERCARPETAS Y AGENDAS. Objetivo: Desarrollo e introducción de las categorías en México. \nNegociación  conproveedores  en China  y Brasil,  consolidación  del forecast.  seguimiento  al proceso  de \nimportación y colocación por cadena.  \n \nEnero  2010 -Enero  2012:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  JR. DE PRODUCTO . \nDESARROLLO  Y GESTI├ôN  DE UNA NUEVA  L├ìNEA  DE PRODUCTOS  UNIVERSITARIOS.  Objetivo:  \nConformar el portafolio de la Línea Universitaria Norma, y desarrollar el posicionamiento de los \nnuevos productos, a través  de actividades BTL  como el ÔÇ£tour universitarioÔÇØ, coordinación del plan  de \nmedios, promociones, lanzamientos y capacitaciones a la fuerza de ventas, diseño de cat├ílogos de \nproductos, seg├║n temporada.  \n \nEnero  2008 -Enero  2010:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. ASISTENTE  DE MERCADEO  \nObjetivo: Facilitar y agilizar la toma de decisiones de las 2 gerencias de producto existentes. \nSeguimiento y control de diferentes procesos. Generación y seguimiento a órdenes de compra. \nArchivo y reporte de gastos. Trabajo con agencias de diseño e investigación de mercados.  \nOtras  empresas  donde  he laborado  \nÔÇó EBC Escuela  Bancaria  y comercial  (Universidad)  2014 -2015  Profesor  a \nnivel licenciatura del Colegio de Mercadotecnia.  \nÔÇó Scholastic  de México  (Editorial).  2007 -2008  Editora  del club  de lectura  \nÔÇó Grupo  Prom  y Promarket  (Agencias  de promociones)  2005 -2007  Ejecutivo \ndecuenta  \nÔÇó FIL Guadalajara . Invitado  Cataluña.  2004  Asistente  de Prensa  y Difusión	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Avanzado", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Mercadotecnia", "institucion": "Universidad de Guadalajara - CUCEA", "anio_graduacion": "No especificado"}, {"nivel": "Ingl├®s avanzado", "carrera": "Idiomas", "institucion": "PROULEX - Programa Universitario de Lenguas Extranjeras U de G", "anio_graduacion": "No especificado"}], "fortalezas": ["Amplia experiencia en gesti├│n de marcas nacionales e internacionales (Norma, Jean Book, Kiut, Ferrari)", "Trayectoria comprobada de 11 a├▒os en una sola empresa con ascenso progresivo", "Expertise en trade marketing y category management con logros destacados (Category Manager de Soriana)", "Capacidad de gesti├│n de presupuestos millonarios (20+ millones de pesos) con optimizaci├│n de ROI", "Experiencia internacional en negociaciones con proveedores en China y Brasil", "Habilidades de liderazgo y gesti├│n de equipos multidisciplinarios", "Perfil vers├ítil: combina experiencia corporativa con docencia universitaria", "Dominio de herramientas tecnol├│gicas (ORACLE, SAP, MS Office)", "Ingl├®s avanzado certificado", "Experiencia completa en ciclo de vida de productos desde concepci├│n hasta post-venta", "Capacidad de construir relaciones institucionales s├│lidas con stakeholders diversos", "Experiencia en m├║ltiples canales: moderno, tradicional y digital"], "areas_de_mejora": ["El CV no especifica a├▒os de graduaci├│n ni fechas exactas de certificaciones acad├®micas", "Podr├¡a beneficiarse de certificaciones adicionales en marketing digital o data analytics", "Experiencia en Capillas Se├▒oriales es relativamente reciente (2 a├▒os), podr├¡a profundizar m├ís en logros cuantificables", "Falta especificar certificaciones en herramientas digitales modernas (Google Analytics, Meta Ads, CRM, etc.)", "No se mencionan conocimientos en metodolog├¡as ├ígiles o transformaci├│n digital", "Podr├¡a ampliar experiencia en e-commerce y marketing digital avanzado", "Ser├¡a valioso incluir m├®tricas espec├¡ficas de resultados obtenidos (% de crecimiento, ROI, market share)", "Falta menci├│n de experiencia en redes sociales y marketing de influencers", "Podr├¡a fortalecer conocimientos en automatizaci├│n de marketing y herramientas de CRM actuales"], "certificaciones": ["C├®dula profesional en Mercadotecnia", "PROULEX - Programa Universitario de Lenguas Extranjeras"], "datos_personales": {"email": "sonic_mh@hotmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "55 4378-9139", "nombre_completo": "Sonia Martinez Hernandez"}, "experiencia_laboral": [{"logros": ["Desarrollo del plan de marketing para las marcas corporativas", "Desarrollo de estrategias de comunicaci├│n interna para colaboradores y vendedores", "Lanzamientos de nuevos productos y servicios", "Definici├│n de portafolio de productos", "Gesti├│n de presupuesto"], "puesto": "Gerente Jr de Marketing", "empresa": "Capillas Se├▒oriales", "periodo": "Septiembre 2024 - Actualidad", "descripcion": "Gesti├│n integral de marketing corporativo para las marcas de la empresa"}, {"logros": ["Desarrollo y ejecuci├│n de actividades de marketing en sedes Morelia y Tapachula", "Organizaci├│n de premiaciones, viajes para fuerza de ventas y eventos para clientes externos", "Negociaci├│n de espacios para prospecci├│n y trato con proveedores", "Construcci├│n de relaciones s├│lidas con instituciones gubernamentales, culturales y medios", "Gesti├│n de presupuesto y auditor├¡as de imagen", "An├ílisis de competencia"], "puesto": "Coordinadora de Marketing para Morelia y Tapachula", "empresa": "Capillas Se├▒oriales", "periodo": "Junio 2022 - Septiembre 2024", "descripcion": "Coordinaci├│n de actividades de marketing en dos sedes, gesti├│n de eventos y relaciones institucionales"}, {"logros": ["Impartici├│n de Investigaci├│n de mercados I y II", "Docencia en Mercadotecnia Digital"], "puesto": "Profesor de Licenciaturas SDM", "empresa": "Universidad Montrer", "periodo": "Febrero 2022", "descripcion": "Docencia a nivel licenciatura en materias de investigaci├│n de mercados y marketing digital"}, {"logros": ["Impartici├│n de Marketing de productos y servicios", "Ense├▒anza de Administraci├│n B├ísica", "Docencia en Plan de negocios"], "puesto": "Profesor a nivel Licenciatura", "empresa": "INESCI - Instituto de Cosmetolog├¡a y Cosmiatr├¡a", "periodo": "Marzo 2020", "descripcion": "Docencia en materias de marketing y administraci├│n"}, {"logros": ["Incremento de ventas a trav├®s de estrategias de Merchandising y Category Management", "Logr├│ ser Stationary Category Manager de Soriana", "Desarrollo del punto de venta con material POP en diferentes cadenas comerciales", "Incremento de indicadores de Sell in y Sell Out", "Administraci├│n y gesti├│n de presupuesto anual superior a 20 millones de pesos", "Optimizaci├│n de recursos para maximizar el retorno de inversi├│n", "Liderazgo de equipo: 2 analistas de TMKT, 1 analista de categor├¡a, 1 asistente"], "puesto": "Gerente de Trade Marketing", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2017 - Abril 2019", "descripcion": "Gesti├│n de trade marketing para canales moderno y tradicional, incremento de ventas mediante estrategias de merchandising"}, {"logros": ["Asegur├│ el desarrollo y crecimiento de marcas juveniles", "Desarrollo de producto y negociaciones con licencias", "Seguimiento a m├¡nimos garantizados y Royalty Reports", "Investigaci├│n de mercados, promociones y campa├▒as publicitarias", "Liderazgo de 1 asistente"], "puesto": "Gerente de Marcas Juveniles", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2015 - Enero 2017", "descripcion": "Gesti├│n integral de marcas juveniles del portafolio (Jean Book, Kiut, Ferrari)"}, {"logros": ["Desarrollo e introducci├│n de categor├¡as en M├®xico", "Negociaci├│n con proveedores en China y Brasil", "Consolidaci├│n del forecast", "Seguimiento al proceso de importaci├│n y colocaci├│n por cadena"], "puesto": "Gerente de Categor├¡a", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2012 - Enero 2015", "descripcion": "Gesti├│n integral de categor├¡as de productos importados (mochilas, loncheras, estuches, supercarpetas y agendas)"}, {"logros": ["Conformaci├│n del portafolio de la L├¡nea Universitaria Norma", "Desarrollo del posicionamiento de nuevos productos", "Actividades BTL como el 'tour universitario'", "Coordinaci├│n del plan de medios, promociones y lanzamientos", "Capacitaciones a la fuerza de ventas", "Dise├▒o de cat├ílogos de productos seg├║n temporada"], "puesto": "Gerente Jr. de Producto", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2010 - Enero 2012", "descripcion": "Desarrollo y gesti├│n de l├¡nea de productos universitarios"}, {"logros": ["Facilit├│ la toma de decisiones de 2 gerencias de producto", "Seguimiento y control de diferentes procesos", "Generaci├│n y seguimiento a ├│rdenes de compra", "Trabajo con agencias de dise├▒o e investigaci├│n de mercados"], "puesto": "Asistente de Mercadeo", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2008 - Enero 2010", "descripcion": "Soporte a gerencias de producto en diversos procesos administrativos y operativos"}, {"logros": [], "puesto": "Profesor a nivel licenciatura", "empresa": "EBC Escuela Bancaria y Comercial", "periodo": "2014 - 2015", "descripcion": "Docencia en el Colegio de Mercadotecnia"}, {"logros": [], "puesto": "Editora del club de lectura", "empresa": "Scholastic de M├®xico", "periodo": "2007 - 2008", "descripcion": "Editorial especializada en contenido educativo"}, {"logros": [], "puesto": "Ejecutivo de cuenta", "empresa": "Grupo Prom y Promarket", "periodo": "2005 - 2007", "descripcion": "Agencias de promociones"}, {"logros": [], "puesto": "Asistente de Prensa y Difusi├│n", "empresa": "FIL Guadalajara - Invitado Catalu├▒a", "periodo": "2004", "descripcion": "Apoyo en actividades de prensa y difusi├│n en la Feria Internacional del Libro"}], "habilidades_blandas": ["Liderazgo", "Gesti├│n de equipos multidisciplinarios", "Comunicaci├│n efectiva", "Negociaci├│n", "Innovaci├│n", "Creatividad", "Orientaci├│n a resultados", "Trabajo colaborativo", "Construcci├│n de relaciones institucionales", "Capacidad anal├¡tica", "Toma de decisiones"], "resumen_profesional": "Gerente de Marketing con m├ís de 20 a├▒os de experiencia profesional, destacando 10+ a├▒os en gesti├│n y desarrollo de marcas reconocidas a nivel nacional e internacional. Trayectoria consolidada en Carvajal Educaci├│n (11 a├▒os) donde ascendi├│ desde Asistente de Mercadeo hasta Gerente de Trade Marketing, gestionando presupuestos superiores a 20 millones de pesos. Experta en estrategias de marketing integral, comunicaci├│n, desarrollo de campa├▒as publicitarias, trade marketing, category management y gesti├│n de productos. Actualmente desempe├▒├índose como Gerente Jr de Marketing en Capillas Se├▒oriales. Combina experiencia corporativa con docencia universitaria en instituciones como Universidad Montrer, INESCI y EBC. Perfil vers├ítil con s├│lidas habilidades en liderazgo de equipos, negociaci├│n y optimizaci├│n de presupuestos, siempre orientada a resultados medibles y sostenibles.", "habilidades_tecnicas": ["Estrategia de marca", "Desarrollo de campa├▒as publicitarias", "Activaciones BTL", "Gesti├│n de productos", "Category Management", "Merchandising", "Trade Marketing", "Investigaci├│n de mercados", "Gesti├│n de presupuestos", "ORACLE", "MS Office", "SAP", "An├ílisis de competencia", "Plan de medios", "Material POP", "Forecast", "Procesos de importaci├│n", "Negociaci├│n con licencias", "Royalty Reports"], "posiciones_recomendadas": ["Gerente de Marketing Senior", "Director de Marketing", "Gerente de Trade Marketing", "Gerente de Marca (Brand Manager)", "Gerente de Category Management", "Director de Comunicaci├│n y Marketing", "Gerente de Marketing Estrat├®gico", "Gerente Regional de Marketing", "Consultor Senior de Marketing", "Gerente de Desarrollo de Productos", "Director de Experiencia del Cliente", "Coordinador Nacional de Marketing", "Gerente de Marketing BTL y Activaciones", "Head of Marketing", "Profesor Universitario de Marketing (tiempo parcial)", "Gerente de Portafolio de Marcas"], "a├▒os_experiencia_total": 20}	Gerente de Marketing con más de 20 años de experiencia profesional, destacando 10+ años en gestión y desarrollo de marcas reconocidas a nivel nacional e internacional. Trayectoria consolidada en Carvajal Educación (11 años) donde ascendió desde Asistente de Mercadeo hasta Gerente de Trade Marketing, gestionando presupuestos superiores a 20 millones de pesos. Experta en estrategias de marketing integral, comunicación, desarrollo de campañas publicitarias, trade marketing, category management y gestión de productos. Actualmente desempeñándose como Gerente Jr de Marketing en Capillas Señoriales. Combina experiencia corporativa con docencia universitaria en instituciones como Universidad Montrer, INESCI y EBC. Perfil versátil con sólidas habilidades en liderazgo de equipos, negociación y optimización de presupuestos, siempre orientada a resultados medibles y sostenibles.	["Amplia experiencia en gesti├│n de marcas nacionales e internacionales (Norma, Jean Book, Kiut, Ferrari)", "Trayectoria comprobada de 11 a├▒os en una sola empresa con ascenso progresivo", "Expertise en trade marketing y category management con logros destacados (Category Manager de Soriana)", "Capacidad de gesti├│n de presupuestos millonarios (20+ millones de pesos) con optimizaci├│n de ROI", "Experiencia internacional en negociaciones con proveedores en China y Brasil", "Habilidades de liderazgo y gesti├│n de equipos multidisciplinarios", "Perfil vers├ítil: combina experiencia corporativa con docencia universitaria", "Dominio de herramientas tecnol├│gicas (ORACLE, SAP, MS Office)", "Ingl├®s avanzado certificado", "Experiencia completa en ciclo de vida de productos desde concepci├│n hasta post-venta", "Capacidad de construir relaciones institucionales s├│lidas con stakeholders diversos", "Experiencia en m├║ltiples canales: moderno, tradicional y digital"]	["El CV no especifica a├▒os de graduaci├│n ni fechas exactas de certificaciones acad├®micas", "Podr├¡a beneficiarse de certificaciones adicionales en marketing digital o data analytics", "Experiencia en Capillas Se├▒oriales es relativamente reciente (2 a├▒os), podr├¡a profundizar m├ís en logros cuantificables", "Falta especificar certificaciones en herramientas digitales modernas (Google Analytics, Meta Ads, CRM, etc.)", "No se mencionan conocimientos en metodolog├¡as ├ígiles o transformaci├│n digital", "Podr├¡a ampliar experiencia en e-commerce y marketing digital avanzado", "Ser├¡a valioso incluir m├®tricas espec├¡ficas de resultados obtenidos (% de crecimiento, ROI, market share)", "Falta menci├│n de experiencia en redes sociales y marketing de influencers", "Podr├¡a fortalecer conocimientos en automatizaci├│n de marketing y herramientas de CRM actuales"]	["Gerente de Marketing Senior", "Director de Marketing", "Gerente de Trade Marketing", "Gerente de Marca (Brand Manager)", "Gerente de Category Management", "Director de Comunicaci├│n y Marketing", "Gerente de Marketing Estrat├®gico", "Gerente Regional de Marketing", "Consultor Senior de Marketing", "Gerente de Desarrollo de Productos", "Director de Experiencia del Cliente", "Coordinador Nacional de Marketing", "Gerente de Marketing BTL y Activaciones", "Head of Marketing", "Profesor Universitario de Marketing (tiempo parcial)", "Gerente de Portafolio de Marcas"]	completed		2025-11-25 17:54:14.941908+00	2025-11-25 17:54:14.941465+00	46.3450448513031	7	7
10	candidates/2025/11/CV_Eliezer.pdf	| www.occ.com.mxELIEZER GODINEZ RAMOS\nTorreón, Coahuila\n(452) 100 1994\neliezer.godinezr@gmail.com\nExperiencia profesional\n- Gerente divisional de operaciones/Comercial en Unimex Digital SA de CV\nnoviembre 2021 - Actual\nPlanificación y ejecución de Estrategias Comerciales y marketing.\n Desarrollo de Productos Digitales \n* Garantizar la disponibilidad de los recursos, staff, incentivos y estructura organizacional para asegurar un\ncrecimiento sustentable.\nAsegurar que el equipo conozca y opere bajo la metodología establecida para obtener un crecimiento\nsustentable de la cartera.\nAnticipar y manejar eficazmente riesgos y problemas operativos para mitigar su impacto mediante planes de\nacción.\nHacer revisiones con el Gerente Regional para asegurar el seguimiento y apego al proceso establecido.\nOtros...\n- Gerente Regional en GRUPO CAPREPA SA DE CV\njulio 2020 - abril 2021\nCoordinar que se lleven a cabo los planes para cubrir las necesidades de la operación en términos de\npersonal, formando parte activa en el reclutamiento, inducción, desarrollo, desempeño, retención y nivel de\ncompromiso de los empleados en la región.\nDetectar y analizar anticipadamente los riesgos y problemas potenciales de la operación con el fin de\nestablecer planes de acción y mitigar el impacto en la región. \nImplementar en toda la región los est├índares de servicio al cliente\n- Gerente divisional de operaciones en PROVIDENT FINANCIERA\njunio 2016 - mayo 2020\nEstablecer y alcanzar el presupuesto de Crecimiento Neto y Cobranza y objetivos de desempeño para\nasegurar una administración sustentable del Presupuesto total de la Organización y lograr el crecimiento y\nrentabilidad del producto.\nDiseñar e implementar planes de negocio considerando crédito, marketing, gente, desempeño y factores\nexternos para alcanzar los objetivos de ventas y cobranza, maximizar los niveles de servicio al cliente,\nmejorar la reputación de la compañía y gestionar la calidad\n- Gerente distrital en AT&T\nseptiembre 2015 - junio 2016\nGERENTE DISTRITAL AT&T MEXICO | Mich \nEstar a cargo de la región asignada y trabajar alineado a los objetivos estratégicos de negocio con el fin de\nimplementar planes para optimizar el desempeño de la región, obtener los resultados esperados y asegurar\nel desarrollo sustentable de la misma.\nCoordinar que se lleven a cabo los planes para cubrir las necesidades de la operación en términos de\npersonal, formando parte activa en el reclutamiento, inducción, desarrollo, desempeño, retención y nive\n| www.occ.com.mxObjetivo profesional\nPuesto: Director comercial\nContribuir de manera profesional al desarrollo y crecimiento alineado a la mística de la empresa.\nHabilidades\nInglés conversacional, Experiencia en sector financiero, Sistema intelisis, Manejo de sindicato, Desarrollo de\nequipos de trabajo, Tiempos y movimientos, Manejo de KPI'S, Experiencia en consultoras, Proyectos de\nmejora, Sistema de gestión, Centro de servicios compartidos, Estrategias de promoción de productos\nFinancieros, Seguros de gastos médicos mayores, Administración de personal: 1 año (Deseable),\nAdministración de inventarios: 1 año (Deseable), Técnica de ventas, Elaboración de presupuestos, An├ílisis e\ninterpretación de estados de resultados, Administración por resultados, Seguridad de Alimentos, Indicadores\nOperativos, Gestión de equipos, Venta productos financieros, Sucursal bancaria, Distribución y tr├ífico,\nAdministración de objetivos, Creditos Empresariales, Arrendamiento puro, Créditos Empresariales, Estrategia\nde venta, Mercados internacionales, Conocimiento en contabilidad, Conocimiento en finanzas, Manejo de\nexcel, Profesionista terminada, Ventas telefónicas, Cartera y Facturación, Conciliaciones / Legales,\nOperaciones Bancarias, Trabajo bajo presión, Solución de problemas, Planeación estratégica, Cobranza en\ncampo, Indicadores de desempeño, MANEJO DE PERSONAL EJECUTIVO, Herramientas de e-commerce,\nDESARROLLO DE PRODUCTOS, MICROFINANZAS, SOFOM, Elabora planes de genración de demanda y\nlos objetivos de venta de todas las rutas de su región, Generación de demanda y elaboración de objetivos de\nventa de todas las rutas de su región, Aplicación de técnicas de segmentación, Planeación de tiempo en\ncampo, Venta de cartera, Creditos Grupales, Seguros de vida, Finanzas y contabilidad, Presupuesto anual,\nManejo de valores y efectivo, Innovación, Servicio al cliente, Venta, Administración de Fondos de Inversión,\nCertificación AMIB 3, Habilidades gerenciales y de liderazgo, Procedimientos administrativos, Habilidad de\norganización, Habilidad de organización, Procedimientos administrativos, Habilidades gerenciales y de\nliderazgo, Telecomunicaciones y redes, Toma de decisiones, Organización trabajo en equipo, Gestionar\nproyectos, Implementación de ERP, Implementación de procesos, Estandarizar de procesos productivo,\nPresupuestos, Desarrollo de plan de marketing, Implemetación y uso estratégico del CRM, Desarrollo de\nestrategias comerciales, Pensamiento estratégico, Crm y erp, Ferretero, Estrategia comercial, Operación,\nAn├ílisis de información, Abastecimiento, Giro Textil, Logisitica, Apertura de mercado, Cobranza, Compañias\nde ventas masivas, Administración de canales de venta, Modelos de dirección y gestión comercial, Control\nde gestión, Niveles organizacionales similares o cinco años a nivel jefatura en un ├írea funcional de una\nempresa, Control de inventarios, Manejo layout, Dirección de equipos de trabajo, Dominio del autoservicio,\nBanca empresarial, Banca empresarial, Licenciatura concluida, Manejo y diseño de productos financieros,\nMarcos regulatorios, Finanzas corporativas, Operaciones y ventas, Gestión de personal, Planogramas,\nDesarrollo de personal, Inventarios, Manejo de gerentes comerciales, Experiencia colocando creditos,\nManejo de varias sucursales, Alianzas estratégicas, Dominio de indicadores comerciales, Manejo de office,\nCoordinación de equipos de trabajo, Manejo de operación de tiendas, Créditos individuales, Comunicación,\nGestionar equipos de trabajo, Experiencia en empresas de prestamos arrendatarios, Experiencia en puestos\ndirectivos, Enfoque a resultados, Enfoque a resultados, Administración y control, Apego a políticas y\nprocedimientos, Contpaq, Contabilidad, Cuentas por cobrar, Contpaq, Experiencia mínima de 5 años como\ngerente de operaciones (preferentemente de servicios), Trabajo bajo procedimientos, Trabajo bajo procesos,\nVentas b2b, Llamadas en frío, Ventas b2b, Prospección con medios electrónicos, Planear y programar visitas\na clientes prospectos, Cierre de ventas prospectación de clientes, Tener automóvil, Manejo de almacén, En\nlogística, Experiencia en ramo inmobiliario, Thinkcell, Ticketing, Crm, Crédito y cobranza, Mercado agricola,\n| www.occ.com.mxVentas técnicas, Office intermedio, Administración de personal, ├ìngles, Dominio de excel, Wms o afin,\nManejo de almacenes, Creditoy cobranza, Conocimiento operación de rutas de detalle, Negociacion,\nHabilidades comerciales, Conocimientos financieros, Franquicias, Cartera de clientes, Financiera, Sofom,\nRegulaciones ante cnbv, Regulaciones ante conducef, Startup, Estrategia de ventas, Cambaceo, Estrategias\ncomerciales, Agroquímicos, Agronomía, Afore, Multinivel, Trabajo en campo, Inglés intermedio avanzado,\nLíder de ventas, Experiencia en ventas, Líder de ventas, Idiomas inglés, Herramientas de planeación\n(kanban, Estrategias de venta, Gestión de equipos de operación, Microfinanzas, Office avanzado,\nComunicación efectiva, Desarrollo comercial, Gestión administrativa y manejo de personal, Inglés intermedio,\nExperiencia en colocación de crédito grupal, Recuperación de cartera, Pymes, Relaciones comerciales,\nLiderazgo, Colocación de crédito automotriz, Buro de crédito, Visita a agencias automotrices\nEducación\n- Universidad Tecmilenio\n2022 - Actual\nMaestría\n- Universidad del Valle de Atemajac\n2005 - 2006\nMaestría\n- Instituto de Ciencias y Estudios Superiores de Michoac├ín\n2001 - 2004\nEstudios Universitarios - titulado\nIdiomas\nInglés B├ísico\nLiga de currículo\nhttps://www.occ.com.mx/empresas/candidatos/cv/16725844?o=4&utm_source=pdf	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico-Conversacional", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad Tecmilenio", "anio_graduacion": "En curso (2022-Actual)"}, {"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad del Valle de Atemajac", "anio_graduacion": "2006"}, {"nivel": "Licenciatura", "carrera": "No especificada", "institucion": "Instituto de Ciencias y Estudios Superiores de Michoac├ín", "anio_graduacion": "2004"}], "fortalezas": ["Amplia experiencia en gesti├│n comercial y operativa a nivel gerencial divisional y regional", "S├│lido conocimiento del sector financiero, microfinanzas y productos crediticios", "Capacidad demostrada para desarrollar e implementar estrategias comerciales exitosas", "Experiencia en gesti├│n integral de equipos (reclutamiento, desarrollo, retenci├│n)", "Habilidad para an├ílisis financiero y administraci├│n de presupuestos complejos", "Manejo avanzado de KPI's e indicadores de desempe├▒o", "Experiencia en transformaci├│n digital y desarrollo de productos digitales", "Capacidad para gestionar m├║ltiples regiones y equipos simult├íneamente", "Conocimiento de marcos regulatorios financieros (CNBV, CONDUSEF)", "Formaci├│n acad├®mica con dos maestr├¡as"], "areas_de_mejora": ["Nivel de ingl├®s b├ísico-conversacional, limitado para posiciones corporativas multinacionales", "Falta de especificaci├│n de las ├íreas de estudio de sus maestr├¡as", "Experiencia relativamente corta en algunas posiciones (menos de 1 a├▒o en Grupo Caprepa)", "CV extenso con demasiadas habilidades listadas que dificulta identificar competencias core", "Ausencia de logros cuantificables espec├¡ficos (porcentajes, cifras, m├®tricas concretas)", "Falta de certificaciones adicionales en gesti├│n de proyectos o metodolog├¡as ├ígiles", "Necesidad de mayor exposici├│n internacional o en empresas globales"], "certificaciones": ["Certificaci├│n AMIB 3"], "datos_personales": {"email": "eliezer.godinezr@gmail.com", "ciudad": "Torre├│n", "estado": "Coahuila", "telefono": "(452) 100 1994", "nombre_completo": "Eliezer Godinez Ramos"}, "experiencia_laboral": [{"logros": ["Garantizar disponibilidad de recursos para crecimiento sustentable", "Implementaci├│n de metodolog├¡a para crecimiento sustentable de cartera", "Manejo eficaz de riesgos y problemas operativos mediante planes de acci├│n"], "puesto": "Gerente Divisional de Operaciones/Comercial", "empresa": "Unimex Digital SA de CV", "periodo": "noviembre 2021 - Actual", "descripcion": "Planificaci├│n y ejecuci├│n de estrategias comerciales y marketing. Desarrollo de productos digitales. Gesti├│n de recursos, staff, incentivos y estructura organizacional."}, {"logros": ["Implementaci├│n de est├índares de servicio al cliente en toda la regi├│n", "Gesti├│n integral del talento humano", "Mitigaci├│n de impactos operativos mediante detecci├│n anticipada de riesgos"], "puesto": "Gerente Regional", "empresa": "Grupo Caprepa SA de CV", "periodo": "julio 2020 - abril 2021", "descripcion": "Coordinaci├│n de planes operativos, gesti├│n de personal (reclutamiento, inducci├│n, desarrollo, desempe├▒o y retenci├│n). An├ílisis de riesgos y establecimiento de planes de acci├│n."}, {"logros": ["Administraci├│n sustentable del presupuesto organizacional", "Logro de crecimiento y rentabilidad del producto", "Maximizaci├│n de niveles de servicio al cliente y mejora de reputaci├│n"], "puesto": "Gerente Divisional de Operaciones", "empresa": "Provident Financiera", "periodo": "junio 2016 - mayo 2020", "descripcion": "Establecimiento y alcance de presupuesto de crecimiento neto y cobranza. Dise├▒o e implementaci├│n de planes de negocio considerando cr├®dito, marketing, gente y desempe├▒o."}, {"logros": ["Alineaci├│n a objetivos estrat├®gicos de negocio", "Optimizaci├│n del desempe├▒o regional", "Desarrollo sustentable de la regi├│n"], "puesto": "Gerente Distrital", "empresa": "AT&T", "periodo": "septiembre 2015 - junio 2016", "descripcion": "Responsable de regi├│n asignada, implementaci├│n de planes para optimizar desempe├▒o regional. Coordinaci├│n de reclutamiento, inducci├│n, desarrollo y retenci├│n de personal."}], "habilidades_blandas": ["Liderazgo", "Trabajo bajo presi├│n", "Soluci├│n de problemas", "Planeaci├│n estrat├®gica", "Pensamiento estrat├®gico", "Toma de decisiones", "Comunicaci├│n efectiva", "Trabajo en equipo", "Organizaci├│n", "Enfoque a resultados", "Negociaci├│n", "Servicio al cliente", "Gesti├│n de equipos", "Desarrollo de personal", "Habilidades gerenciales", "Innovaci├│n", "Apego a pol├¡ticas y procedimientos"], "resumen_profesional": "Profesional con 9 a├▒os de experiencia en posiciones gerenciales de alto nivel en sectores financiero, telecomunicaciones y servicios digitales. Especializado en gesti├│n de operaciones comerciales, desarrollo de estrategias de negocio, administraci├│n de productos financieros y liderazgo de equipos multidisciplinarios. Amplia experiencia en microfinanzas, colocaci├│n de cr├®ditos, cobranza y desarrollo de productos digitales. Con dos maestr├¡as y certificaciones en el sector financiero, ha demostrado capacidad para alcanzar objetivos de crecimiento, rentabilidad y optimizaci├│n operativa en diferentes regiones y organizaciones.", "habilidades_tecnicas": ["Sistema Intelisis", "Manejo de KPI's", "Excel avanzado", "CRM y ERP", "Implementaci├│n de ERP", "WMS", "Office avanzado", "Contpaq", "Contabilidad y Finanzas", "An├ílisis e interpretaci├│n de estados financieros", "Elaboraci├│n de presupuestos", "Manejo de valores y efectivo", "Sistema de gesti├│n", "Herramientas de e-commerce", "ThinkCell", "Ticketing", "Planogramas", "Control de inventarios", "Administraci├│n de Fondos de Inversi├│n", "Certificaci├│n AMIB 3", "Bur├│ de cr├®dito", "Cr├®ditos empresariales y grupales", "Arrendamiento puro", "Productos financieros", "Microfinanzas SOFOM", "Marcos regulatorios CNBV y CONDUSEF"], "posiciones_recomendadas": ["Director Comercial", "Director de Operaciones", "Gerente General Regional", "Director de Desarrollo de Negocios", "VP de Operaciones Comerciales", "Director de Estrategia Comercial", "Gerente General de Microfinanzas", "Director de Productos Financieros", "Director Regional de Ventas", "COO (Chief Operating Officer) en empresas medianas", "Director de Transformaci├│n Digital", "Gerente General de SOFOM o Financiera"], "a├▒os_experiencia_total": 9}	Profesional con 9 años de experiencia en posiciones gerenciales de alto nivel en sectores financiero, telecomunicaciones y servicios digitales. Especializado en gestión de operaciones comerciales, desarrollo de estrategias de negocio, administración de productos financieros y liderazgo de equipos multidisciplinarios. Amplia experiencia en microfinanzas, colocación de créditos, cobranza y desarrollo de productos digitales. Con dos maestrías y certificaciones en el sector financiero, ha demostrado capacidad para alcanzar objetivos de crecimiento, rentabilidad y optimización operativa en diferentes regiones y organizaciones.	["Amplia experiencia en gesti├│n comercial y operativa a nivel gerencial divisional y regional", "S├│lido conocimiento del sector financiero, microfinanzas y productos crediticios", "Capacidad demostrada para desarrollar e implementar estrategias comerciales exitosas", "Experiencia en gesti├│n integral de equipos (reclutamiento, desarrollo, retenci├│n)", "Habilidad para an├ílisis financiero y administraci├│n de presupuestos complejos", "Manejo avanzado de KPI's e indicadores de desempe├▒o", "Experiencia en transformaci├│n digital y desarrollo de productos digitales", "Capacidad para gestionar m├║ltiples regiones y equipos simult├íneamente", "Conocimiento de marcos regulatorios financieros (CNBV, CONDUSEF)", "Formaci├│n acad├®mica con dos maestr├¡as"]	["Nivel de ingl├®s b├ísico-conversacional, limitado para posiciones corporativas multinacionales", "Falta de especificaci├│n de las ├íreas de estudio de sus maestr├¡as", "Experiencia relativamente corta en algunas posiciones (menos de 1 a├▒o en Grupo Caprepa)", "CV extenso con demasiadas habilidades listadas que dificulta identificar competencias core", "Ausencia de logros cuantificables espec├¡ficos (porcentajes, cifras, m├®tricas concretas)", "Falta de certificaciones adicionales en gesti├│n de proyectos o metodolog├¡as ├ígiles", "Necesidad de mayor exposici├│n internacional o en empresas globales"]	["Director Comercial", "Director de Operaciones", "Gerente General Regional", "Director de Desarrollo de Negocios", "VP de Operaciones Comerciales", "Director de Estrategia Comercial", "Gerente General de Microfinanzas", "Director de Productos Financieros", "Director Regional de Ventas", "COO (Chief Operating Officer) en empresas medianas", "Director de Transformaci├│n Digital", "Gerente General de SOFOM o Financiera"]	completed		2025-11-26 23:25:32.925918+00	2025-11-26 23:25:32.925232+00	33.57303524017334	11	7
6	candidates/2025/11/Leonardo_Albert_Cv_1.pdf	LEONARDO ALBERT HERN├üNDEZ MELCHOR\nEstudiante de Desarrollo de Software Multiplataforma | Técnico en Electromec├ínica Industrial\n720 429 2027 leonardohm1904@gmail.com www.linkedin.com/in/leo-hm-2a222b250 Toluca, México\nPERFIL PROFESIONAL\nEstudiante de Desarrollo de Software Multiplataforma con una base en electromec├ínica industrial, buscando aplicar mis habilidades técnicas y \ncreativas en el desarrollo de soluciones web innovadoras. Experiencia en el desarrollo de aplicaciones web utilizando PHP, Laravel, React y \nJavaScript, así como en el manejo de bases de datos SQL y NoSQL. Apasionado por el aprendizaje continuo y la resolución de problemas, con un \nenfoque en la creación de aplicaciones eficientes y de alta calidad.\nPROYECTOS\nSistema de Gestión de Pacientes Clínicos (PHP) Lerma, México\nDesarrollador web 05/2024 - 08/2024\nDesarrollé una aplicación web completa para la gestión de pacientes en clínicas, utilizando PHP.\nImplementé funcionalidades para el registro de pacientes, historial médico, citas y gestión de expedientes.\nCreación de una interfaz de usuario intuitiva para facilitar la interacción con el sistema.\nInvernadero IoT y Sistema de Control de Pacientes (React y Laravel) Lerma, México\nDesarrollador Full-Stack 09/2024 - 12/2024\nDesarrollé un sistema IoT para la monitorización y control de un invernadero, utilizando sensores y actuadores.\nCreé una aplicación web con React para la visualización de datos del invernadero y el control remoto de dispositivos.\nRediseñé y mejoré el sistema de control de pacientes, utilizando el framework Laravel para una arquitectura m├ís robusta y escalable.\nSistema IoT de Control de Inventarios (Vite + React). Lerma, México\nDesarrollador Full-Stack 01/2025 - 04/2025\nDesarrollé un sistema IoT para el control de inventarios, que incluye la conexión de dispositivos IoT a una aplicación web.\nUtilicé Vite y React para crear una interfaz de usuario moderna y din├ímica para la gestión de inventarios.\nImplementé funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generación de informes.\nFORTALEZAS\nTrabajo en equipo\nColaboración efectiva con otros \nestudiantes en proyectos de desarrollo, \naportando ideas y conocimientos para \nlograr objetivos comunes.Aprendizaje continuo\nPasión por aprender nuevas tecnologías \ny metodologías de desarrollo, \nmanteniéndome actualizado con las \n├║ltimas tendencias en la industria.Resolución de Problemas\nCapacidad para analizar y resolver \nproblemas complejos de software y \nhardware, encontrando soluciones \neficientes y creativas.\nEDUCACI├ôN\nCONALEP Plantel Toluca Toluca, México\nElectromec├ínica Industrial 2019 - 2022\nUniversidad Tecnológica del Valle de Toluca Lerma, México\nTSU en Tecnologías de la Información ├ürea Desarrollo de Software Multiplataforma 2023 - Presente\nIDIOMAS\nEspañolNativo InglésBase\nHABILIDADES\nDesarrollo WebGestión de Bases de DatosControl de VersionesComunicación TécnicaDocumentaciónCoordinación de equipo\nNormas y est├índares de diseñoResolución de ProblemasAprendizaje ContinuoTrabajo en Equipo\nwww.enhancv.com¯ü¡Desarr ollado porÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\n¯Çò ¯ÇÑ G	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "T├®cnico", "carrera": "Electromec├ínica Industrial", "institucion": "CONALEP Plantel Toluca", "anio_graduacion": "2022"}, {"nivel": "TSU", "carrera": "Tecnolog├¡as de la Informaci├│n - ├ürea Desarrollo de Software Multiplataforma", "institucion": "Universidad Tecnol├│gica del Valle de Toluca", "anio_graduacion": "En curso (2023 - Presente)"}], "fortalezas": ["Versatilidad t├®cnica: Combina conocimientos de electromec├ínica con desarrollo de software, ideal para proyectos IoT", "Stack tecnol├│gico moderno: Dominio de tecnolog├¡as actuales como React, Laravel, Vite y PHP", "Experiencia Full-Stack: Capacidad demostrada para trabajar tanto en frontend como backend", "Enfoque pr├íctico: Portfolio con tres proyectos completos que muestran aplicaci├│n real de conocimientos", "Actitud proactiva: Fuerte compromiso con el aprendizaje continuo y actualizaci├│n tecnol├│gica", "Habilidades colaborativas: Experiencia trabajando en equipo y coordinando proyectos", "Creatividad en soluciones: Capacidad para desarrollar aplicaciones innovadoras integrando IoT con aplicaciones web"], "areas_de_mejora": ["Nivel de ingl├®s: Mejorar el dominio del idioma para acceder a m├ís recursos t├®cnicos y oportunidades internacionales", "Experiencia profesional: Buscar oportunidades de pr├ícticas o trabajo en empresas para complementar experiencia acad├®mica", "Certificaciones: Obtener certificaciones oficiales en tecnolog├¡as clave (AWS, Azure, React, Laravel) para validar conocimientos", "Metodolog├¡as ├ígiles: Ampliar conocimientos en SCRUM, Kanban y otras metodolog├¡as de desarrollo", "Testing: Profundizar en pruebas unitarias, integraci├│n y automatizaci├│n de testing", "DevOps: Desarrollar habilidades en CI/CD, Docker, contenedores y deployment", "Proyectos con mayor escala: Trabajar en aplicaciones con mayor volumen de usuarios y complejidad arquitect├│nica", "Networking profesional: Participar en comunidades de desarrolladores, meetups y eventos de tecnolog├¡a"], "certificaciones": [], "datos_personales": {"email": "leonardohm1904@gmail.com", "ciudad": "Toluca", "estado": "M├®xico", "telefono": "720 429 2027", "nombre_completo": "Leonardo Albert Hern├índez Melchor"}, "experiencia_laboral": [{"logros": ["Desarroll├│ una aplicaci├│n web completa para la gesti├│n de pacientes en cl├¡nicas utilizando PHP", "Implement├│ funcionalidades para el registro de pacientes, historial m├®dico, citas y gesti├│n de expedientes", "Cre├│ una interfaz de usuario intuitiva para facilitar la interacci├│n con el sistema"], "puesto": "Desarrollador Web", "empresa": "Proyecto Acad├®mico", "periodo": "05/2024 - 08/2024", "descripcion": "Sistema de Gesti├│n de Pacientes Cl├¡nicos desarrollado en PHP"}, {"logros": ["Desarroll├│ un sistema IoT para la monitorizaci├│n y control de un invernadero utilizando sensores y actuadores", "Cre├│ una aplicaci├│n web con React para la visualizaci├│n de datos del invernadero y el control remoto de dispositivos", "Redise├▒├│ y mejor├│ el sistema de control de pacientes utilizando Laravel para una arquitectura m├ís robusta y escalable"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "09/2024 - 12/2024", "descripcion": "Invernadero IoT y Sistema de Control de Pacientes utilizando React y Laravel"}, {"logros": ["Desarroll├│ un sistema IoT para el control de inventarios con conexi├│n de dispositivos IoT a una aplicaci├│n web", "Utiliz├│ Vite y React para crear una interfaz de usuario moderna y din├ímica para la gesti├│n de inventarios", "Implement├│ funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generaci├│n de informes"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "01/2025 - 04/2025", "descripcion": "Sistema IoT de Control de Inventarios desarrollado con Vite + React"}], "habilidades_blandas": ["Trabajo en equipo", "Aprendizaje continuo", "Resoluci├│n de problemas", "Comunicaci├│n t├®cnica", "Coordinaci├│n de equipo", "Colaboraci├│n efectiva", "Pensamiento creativo"], "resumen_profesional": "Estudiante avanzado de Desarrollo de Software Multiplataforma con formaci├│n t├®cnica en Electromec├ínica Industrial. Perfil junior con aproximadamente 1 a├▒o de experiencia pr├íctica en desarrollo de aplicaciones web y sistemas IoT a trav├®s de proyectos acad├®micos. Demuestra competencia en tecnolog├¡as modernas como PHP, Laravel, React y JavaScript, con capacidad para desarrollar soluciones full-stack. Posee una combinaci├│n ├║nica de habilidades t├®cnicas en software y conocimientos de hardware, lo que le permite abordar proyectos IoT de manera integral. Destaca por su enfoque en el aprendizaje continuo y su capacidad para resolver problemas complejos de forma creativa.", "habilidades_tecnicas": ["PHP", "Laravel", "React", "JavaScript", "Vite", "Bases de datos SQL", "Bases de datos NoSQL", "Desarrollo Web", "IoT (Internet of Things)", "Control de Versiones", "Gesti├│n de Bases de Datos", "Normas y est├índares de dise├▒o", "Documentaci├│n"], "posiciones_recomendadas": ["Desarrollador Junior Full-Stack", "Desarrollador Web Junior (PHP/Laravel)", "Desarrollador Frontend Junior (React)", "Desarrollador de Aplicaciones IoT Junior", "Practicante de Desarrollo de Software", "Desarrollador Backend Junior (PHP/Laravel)", "Ingeniero de Software Junior", "Desarrollador de Sistemas Web", "T├®cnico Desarrollador de Aplicaciones Web", "Asistente de Desarrollo de Software"], "a├▒os_experiencia_total": 1}	Estudiante avanzado de Desarrollo de Software Multiplataforma con formación técnica en Electromec├ínica Industrial. Perfil junior con aproximadamente 1 año de experiencia pr├íctica en desarrollo de aplicaciones web y sistemas IoT a través de proyectos académicos. Demuestra competencia en tecnologías modernas como PHP, Laravel, React y JavaScript, con capacidad para desarrollar soluciones full-stack. Posee una combinación ├║nica de habilidades técnicas en software y conocimientos de hardware, lo que le permite abordar proyectos IoT de manera integral. Destaca por su enfoque en el aprendizaje continuo y su capacidad para resolver problemas complejos de forma creativa.	["Versatilidad t├®cnica: Combina conocimientos de electromec├ínica con desarrollo de software, ideal para proyectos IoT", "Stack tecnol├│gico moderno: Dominio de tecnolog├¡as actuales como React, Laravel, Vite y PHP", "Experiencia Full-Stack: Capacidad demostrada para trabajar tanto en frontend como backend", "Enfoque pr├íctico: Portfolio con tres proyectos completos que muestran aplicaci├│n real de conocimientos", "Actitud proactiva: Fuerte compromiso con el aprendizaje continuo y actualizaci├│n tecnol├│gica", "Habilidades colaborativas: Experiencia trabajando en equipo y coordinando proyectos", "Creatividad en soluciones: Capacidad para desarrollar aplicaciones innovadoras integrando IoT con aplicaciones web"]	["Nivel de ingl├®s: Mejorar el dominio del idioma para acceder a m├ís recursos t├®cnicos y oportunidades internacionales", "Experiencia profesional: Buscar oportunidades de pr├ícticas o trabajo en empresas para complementar experiencia acad├®mica", "Certificaciones: Obtener certificaciones oficiales en tecnolog├¡as clave (AWS, Azure, React, Laravel) para validar conocimientos", "Metodolog├¡as ├ígiles: Ampliar conocimientos en SCRUM, Kanban y otras metodolog├¡as de desarrollo", "Testing: Profundizar en pruebas unitarias, integraci├│n y automatizaci├│n de testing", "DevOps: Desarrollar habilidades en CI/CD, Docker, contenedores y deployment", "Proyectos con mayor escala: Trabajar en aplicaciones con mayor volumen de usuarios y complejidad arquitect├│nica", "Networking profesional: Participar en comunidades de desarrolladores, meetups y eventos de tecnolog├¡a"]	["Desarrollador Junior Full-Stack", "Desarrollador Web Junior (PHP/Laravel)", "Desarrollador Frontend Junior (React)", "Desarrollador de Aplicaciones IoT Junior", "Practicante de Desarrollo de Software", "Desarrollador Backend Junior (PHP/Laravel)", "Ingeniero de Software Junior", "Desarrollador de Sistemas Web", "T├®cnico Desarrollador de Aplicaciones Web", "Asistente de Desarrollo de Software"]	completed		2025-11-25 17:54:40.790882+00	2025-11-25 17:54:40.789631+00	25.836920022964478	8	7
7	candidates/2025/11/CVJULIANCORTESRODRIGUEZ.pdf	JULIAN CORTES RODRIGUEZ\nMichoac├ín  57337\njuliancortesrodriguez9_gmk@indeedemail.com\n4251404837\nMorelia\nDispuesto a trasladarse a: cualquier parte\nExperiencia laboral\nCoordinador de oficinas en desarrollo\nQualitas Compañia de Seguros\nenero 2024 - septiembre 2024\nLlevar a cabo el seguimiento de ventas de diferentes oficinas, así mismo como la visita periódicamente.\nJEFE DE VENTAS\nSIDRAL AGA -LOBARDIA\ndiciembre 2021 - diciembre 2023\nGERENTE ADMINISTRATIVO\nAGR├ìCOLA LOMBARDIA SA DE CV\nenero 2019 - diciembre 2021\nMOTIVO DE SEPARACION: TERMINO DE CONTRATO\nJEFE INMEDIATO: JUAN PABLO\nGERENTE SERVICIOS FINANCIEROS\nBANCO AZTECA\nenero 2013 - julio 2018\nMOTIVO DE SEPARACION: CAMBIO DE PUESTO\nTEL├ëFONO: 4433090611 HERN├üN DANILO OLIVOS\nEducación y formación\nLICENCIADO EN ADMINISTRACION Y FINANZAS en RIESGO FINANCIERO Y\nCOMERCIO EXTERIOR\nHabilidades, conocimientos e idiomas\nÔÇóNOMBRE: JULIAN CORTES RODRIGUEZ\nFECHA DE NACIMIENTO: 04 DE FEBRERO\n1992\nCURP: CORJ920204HMNRDL03\nRFC: CORJP20204KY1\nCARRERA: LIC. ADMINISTRACI├ôN Y\nFINANZAS (TITULADO)\nLOCALIDAD TACAMBARO DE CODALLOS\nFECHA O8/03/2024\nT ELEFONO: 4251404837 (TAMBIEN SE PUEDE LLAMAR POR W.)\nCORREO: CORTESFR2013@GMAIL.COM	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Administraci├│n y Finanzas con especialidad en Riesgo Financiero y Comercio Exterior", "institucion": "No especificada", "anio_graduacion": "Titulado - a├▒o no especificado"}], "fortalezas": ["Amplia experiencia en gesti├│n financiera y administrativa", "Trayectoria progresiva en puestos de liderazgo", "Experiencia diversificada en m├║ltiples sectores (financiero, agr├¡cola, bebidas, seguros)", "Formaci├│n acad├®mica s├│lida y titulado", "Disponibilidad para trasladarse", "Experiencia en gesti├│n de equipos y coordinaci├│n de oficinas"], "areas_de_mejora": ["Falta de detalle en logros cuantificables en experiencias laborales", "No se especifican certificaciones adicionales o capacitaciones recientes", "Ausencia de idiomas adicionales (ingl├®s u otros)", "Falta informaci├│n sobre herramientas tecnol├│gicas y software especializado", "CV requiere mejor estructura y formato profesional", "No se detallan responsabilidades espec├¡ficas en varios puestos"], "certificaciones": [], "datos_personales": {"email": "cortesfr2013@gmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4251404837", "nombre_completo": "Julian Cortes Rodriguez"}, "experiencia_laboral": [{"logros": [], "puesto": "Coordinador de oficinas en desarrollo", "empresa": "Qualitas Compa├▒├¡a de Seguros", "periodo": "enero 2024 - septiembre 2024", "descripcion": "Llevar a cabo el seguimiento de ventas de diferentes oficinas, as├¡ como realizar visitas peri├│dicamente."}, {"logros": [], "puesto": "Jefe de Ventas", "empresa": "Sidral Aga - Lombardia", "periodo": "diciembre 2021 - diciembre 2023", "descripcion": "No especificada"}, {"logros": [], "puesto": "Gerente Administrativo", "empresa": "Agr├¡cola Lombardia SA de CV", "periodo": "enero 2019 - diciembre 2021", "descripcion": "No especificada"}, {"logros": [], "puesto": "Gerente Servicios Financieros", "empresa": "Banco Azteca", "periodo": "enero 2013 - julio 2018", "descripcion": "No especificada"}], "habilidades_blandas": ["Liderazgo de equipos", "Coordinaci├│n", "Seguimiento y control", "Gesti├│n administrativa"], "resumen_profesional": "Profesional con m├ís de 11 a├▒os de experiencia en sectores financiero, comercial y seguros. Licenciado titulado en Administraci├│n y Finanzas con especialidad en Riesgo Financiero y Comercio Exterior. Trayectoria destacada en puestos gerenciales y de coordinaci├│n, con experiencia en Banco Azteca como Gerente de Servicios Financieros, gesti├│n administrativa en sector agr├¡cola, direcci├│n comercial en industria de bebidas y coordinaci├│n de oficinas en el sector asegurador. Perfil orientado a resultados con capacidad de supervisi├│n de equipos y seguimiento de objetivos comerciales.", "habilidades_tecnicas": ["Administraci├│n Financiera", "Riesgo Financiero", "Comercio Exterior", "Gesti├│n de Ventas", "Coordinaci├│n de Oficinas", "Servicios Financieros"], "posiciones_recomendadas": ["Gerente Comercial Regional", "Gerente de Sucursal Bancaria", "Director de Operaciones", "Gerente de Desarrollo de Negocios", "Coordinador Regional de Ventas", "Gerente de Administraci├│n y Finanzas", "Analista Senior de Riesgos Financieros", "Subgerente de Zona en Sector Seguros"], "a├▒os_experiencia_total": 11}	Profesional con más de 11 años de experiencia en sectores financiero, comercial y seguros. Licenciado titulado en Administración y Finanzas con especialidad en Riesgo Financiero y Comercio Exterior. Trayectoria destacada en puestos gerenciales y de coordinación, con experiencia en Banco Azteca como Gerente de Servicios Financieros, gestión administrativa en sector agrícola, dirección comercial en industria de bebidas y coordinación de oficinas en el sector asegurador. Perfil orientado a resultados con capacidad de supervisión de equipos y seguimiento de objetivos comerciales.	["Amplia experiencia en gesti├│n financiera y administrativa", "Trayectoria progresiva en puestos de liderazgo", "Experiencia diversificada en m├║ltiples sectores (financiero, agr├¡cola, bebidas, seguros)", "Formaci├│n acad├®mica s├│lida y titulado", "Disponibilidad para trasladarse", "Experiencia en gesti├│n de equipos y coordinaci├│n de oficinas"]	["Falta de detalle en logros cuantificables en experiencias laborales", "No se especifican certificaciones adicionales o capacitaciones recientes", "Ausencia de idiomas adicionales (ingl├®s u otros)", "Falta informaci├│n sobre herramientas tecnol├│gicas y software especializado", "CV requiere mejor estructura y formato profesional", "No se detallan responsabilidades espec├¡ficas en varios puestos"]	["Gerente Comercial Regional", "Gerente de Sucursal Bancaria", "Director de Operaciones", "Gerente de Desarrollo de Negocios", "Coordinador Regional de Ventas", "Gerente de Administraci├│n y Finanzas", "Analista Senior de Riesgos Financieros", "Subgerente de Zona en Sector Seguros"]	completed		2025-11-25 19:26:27.207722+00	2025-11-25 19:26:27.207245+00	18.93588924407959	9	7
9	candidates/2025/11/Leonardo_Albert_Cv_1_nQD4JVZ.pdf	LEONARDO ALBERT HERN├üNDEZ MELCHOR\nEstudiante de Desarrollo de Software Multiplataforma | Técnico en Electromec├ínica Industrial\n720 429 2027 leonardohm1904@gmail.com www.linkedin.com/in/leo-hm-2a222b250 Toluca, México\nPERFIL PROFESIONAL\nEstudiante de Desarrollo de Software Multiplataforma con una base en electromec├ínica industrial, buscando aplicar mis habilidades técnicas y \ncreativas en el desarrollo de soluciones web innovadoras. Experiencia en el desarrollo de aplicaciones web utilizando PHP, Laravel, React y \nJavaScript, así como en el manejo de bases de datos SQL y NoSQL. Apasionado por el aprendizaje continuo y la resolución de problemas, con un \nenfoque en la creación de aplicaciones eficientes y de alta calidad.\nPROYECTOS\nSistema de Gestión de Pacientes Clínicos (PHP) Lerma, México\nDesarrollador web 05/2024 - 08/2024\nDesarrollé una aplicación web completa para la gestión de pacientes en clínicas, utilizando PHP.\nImplementé funcionalidades para el registro de pacientes, historial médico, citas y gestión de expedientes.\nCreación de una interfaz de usuario intuitiva para facilitar la interacción con el sistema.\nInvernadero IoT y Sistema de Control de Pacientes (React y Laravel) Lerma, México\nDesarrollador Full-Stack 09/2024 - 12/2024\nDesarrollé un sistema IoT para la monitorización y control de un invernadero, utilizando sensores y actuadores.\nCreé una aplicación web con React para la visualización de datos del invernadero y el control remoto de dispositivos.\nRediseñé y mejoré el sistema de control de pacientes, utilizando el framework Laravel para una arquitectura m├ís robusta y escalable.\nSistema IoT de Control de Inventarios (Vite + React). Lerma, México\nDesarrollador Full-Stack 01/2025 - 04/2025\nDesarrollé un sistema IoT para el control de inventarios, que incluye la conexión de dispositivos IoT a una aplicación web.\nUtilicé Vite y React para crear una interfaz de usuario moderna y din├ímica para la gestión de inventarios.\nImplementé funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generación de informes.\nFORTALEZAS\nTrabajo en equipo\nColaboración efectiva con otros \nestudiantes en proyectos de desarrollo, \naportando ideas y conocimientos para \nlograr objetivos comunes.Aprendizaje continuo\nPasión por aprender nuevas tecnologías \ny metodologías de desarrollo, \nmanteniéndome actualizado con las \n├║ltimas tendencias en la industria.Resolución de Problemas\nCapacidad para analizar y resolver \nproblemas complejos de software y \nhardware, encontrando soluciones \neficientes y creativas.\nEDUCACI├ôN\nCONALEP Plantel Toluca Toluca, México\nElectromec├ínica Industrial 2019 - 2022\nUniversidad Tecnológica del Valle de Toluca Lerma, México\nTSU en Tecnologías de la Información ├ürea Desarrollo de Software Multiplataforma 2023 - Presente\nIDIOMAS\nEspañolNativo InglésBase\nHABILIDADES\nDesarrollo WebGestión de Bases de DatosControl de VersionesComunicación TécnicaDocumentaciónCoordinación de equipo\nNormas y est├índares de diseñoResolución de ProblemasAprendizaje ContinuoTrabajo en Equipo\nwww.enhancv.com¯ü¡Desarr ollado porÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\n¯Çò ¯ÇÑ G	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "T├®cnico", "carrera": "Electromec├ínica Industrial", "institucion": "CONALEP Plantel Toluca", "anio_graduacion": "2022"}, {"nivel": "TSU", "carrera": "Tecnolog├¡as de la Informaci├│n ├ürea Desarrollo de Software Multiplataforma", "institucion": "Universidad Tecnol├│gica del Valle de Toluca", "anio_graduacion": "En curso (2023 - Presente)"}], "fortalezas": ["Capacidad de desarrollo Full-Stack con experiencia en frontend (React) y backend (PHP, Laravel)", "Experiencia pr├íctica en desarrollo de sistemas IoT con integraci├│n de sensores y actuadores", "Habilidad para crear interfaces de usuario intuitivas y modernas", "Fuerte enfoque en el aprendizaje continuo y adaptaci├│n a nuevas tecnolog├¡as", "Experiencia en gesti├│n de bases de datos SQL y NoSQL", "Capacidad para trabajar en proyectos completos desde la planificaci├│n hasta la implementaci├│n", "Formaci├│n t├®cnica diversa que combina electromec├ínica y desarrollo de software", "Habilidades de resoluci├│n de problemas complejos de software y hardware"], "areas_de_mejora": ["Nivel de ingl├®s: mejorar de b├ísico a intermedio-avanzado para acceder a m├ís recursos y oportunidades", "Experiencia laboral profesional: transitar de proyectos acad├®micos a entornos empresariales reales", "Certificaciones profesionales en tecnolog├¡as clave (React, Laravel, AWS, etc.)", "Experiencia en metodolog├¡as ├ígiles y herramientas de gesti├│n de proyectos", "Portafolio en l├¡nea o GitHub m├ís robusto con proyectos documentados", "Conocimientos en testing y calidad de software", "Experiencia con servicios en la nube (AWS, Azure, Google Cloud)", "Completar la carrera de TSU para obtener el t├¡tulo oficial"], "certificaciones": [], "datos_personales": {"email": "leonardohm1904@gmail.com", "ciudad": "Toluca", "estado": "M├®xico", "telefono": "720 429 2027", "nombre_completo": "Leonardo Albert Hern├índez Melchor"}, "experiencia_laboral": [{"logros": ["Desarroll├│ una aplicaci├│n web completa para la gesti├│n de pacientes en cl├¡nicas utilizando PHP", "Implement├│ funcionalidades para el registro de pacientes, historial m├®dico, citas y gesti├│n de expedientes", "Cre├│ una interfaz de usuario intuitiva para facilitar la interacci├│n con el sistema"], "puesto": "Desarrollador Web", "empresa": "Proyecto Acad├®mico", "periodo": "05/2024 - 08/2024", "descripcion": "Sistema de Gesti├│n de Pacientes Cl├¡nicos desarrollado con PHP para la gesti├│n de pacientes en cl├¡nicas"}, {"logros": ["Desarroll├│ un sistema IoT para la monitorizaci├│n y control de un invernadero, utilizando sensores y actuadores", "Cre├│ una aplicaci├│n web con React para la visualizaci├│n de datos del invernadero y el control remoto de dispositivos", "Redise├▒├│ y mejor├│ el sistema de control de pacientes, utilizando el framework Laravel para una arquitectura m├ís robusta y escalable"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "09/2024 - 12/2024", "descripcion": "Desarrollo de Invernadero IoT y Sistema de Control de Pacientes utilizando React y Laravel"}, {"logros": ["Desarroll├│ un sistema IoT para el control de inventarios con conexi├│n de dispositivos IoT a una aplicaci├│n web", "Utiliz├│ Vite y React para crear una interfaz de usuario moderna y din├ímica para la gesti├│n de inventarios", "Implement├│ funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generaci├│n de informes"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "01/2025 - 04/2025", "descripcion": "Sistema IoT de Control de Inventarios desarrollado con Vite + React"}], "habilidades_blandas": ["Trabajo en equipo", "Colaboraci├│n efectiva", "Aprendizaje continuo", "Resoluci├│n de problemas", "Comunicaci├│n t├®cnica", "Coordinaci├│n de equipo", "An├ílisis de problemas complejos", "Creatividad"], "resumen_profesional": "Estudiante de Desarrollo de Software Multiplataforma con formaci├│n t├®cnica en electromec├ínica industrial, enfocado en el desarrollo de soluciones web innovadoras. Cuenta con experiencia pr├íctica en el desarrollo de aplicaciones web utilizando tecnolog├¡as modernas como PHP, Laravel, React y JavaScript, con especializaci├│n en sistemas IoT. Ha demostrado capacidad para desarrollar proyectos completos desde la concepci├│n hasta la implementaci├│n, incluyendo sistemas de gesti├│n cl├¡nica, control de invernaderos y gesti├│n de inventarios. Destaca por su pasi├│n por el aprendizaje continuo y la resoluci├│n creativa de problemas t├®cnicos complejos.", "habilidades_tecnicas": ["PHP", "Laravel", "React", "JavaScript", "Vite", "SQL", "NoSQL", "Desarrollo Web", "IoT", "Gesti├│n de Bases de Datos", "Control de Versiones", "Normas y est├índares de dise├▒o", "Documentaci├│n"], "posiciones_recomendadas": ["Desarrollador Junior Full-Stack", "Desarrollador Web Junior (PHP/Laravel)", "Desarrollador Frontend Junior (React)", "Desarrollador de Aplicaciones IoT Junior", "Programador Web Junior", "Desarrollador de Software Junior", "Practicante de Desarrollo de Software", "Desarrollador Junior de Sistemas de Gesti├│n", "T├®cnico Programador", "Asistente de Desarrollo de Software"], "a├▒os_experiencia_total": 1}	Estudiante de Desarrollo de Software Multiplataforma con formación técnica en electromec├ínica industrial, enfocado en el desarrollo de soluciones web innovadoras. Cuenta con experiencia pr├íctica en el desarrollo de aplicaciones web utilizando tecnologías modernas como PHP, Laravel, React y JavaScript, con especialización en sistemas IoT. Ha demostrado capacidad para desarrollar proyectos completos desde la concepción hasta la implementación, incluyendo sistemas de gestión clínica, control de invernaderos y gestión de inventarios. Destaca por su pasión por el aprendizaje continuo y la resolución creativa de problemas técnicos complejos.	["Capacidad de desarrollo Full-Stack con experiencia en frontend (React) y backend (PHP, Laravel)", "Experiencia pr├íctica en desarrollo de sistemas IoT con integraci├│n de sensores y actuadores", "Habilidad para crear interfaces de usuario intuitivas y modernas", "Fuerte enfoque en el aprendizaje continuo y adaptaci├│n a nuevas tecnolog├¡as", "Experiencia en gesti├│n de bases de datos SQL y NoSQL", "Capacidad para trabajar en proyectos completos desde la planificaci├│n hasta la implementaci├│n", "Formaci├│n t├®cnica diversa que combina electromec├ínica y desarrollo de software", "Habilidades de resoluci├│n de problemas complejos de software y hardware"]	["Nivel de ingl├®s: mejorar de b├ísico a intermedio-avanzado para acceder a m├ís recursos y oportunidades", "Experiencia laboral profesional: transitar de proyectos acad├®micos a entornos empresariales reales", "Certificaciones profesionales en tecnolog├¡as clave (React, Laravel, AWS, etc.)", "Experiencia en metodolog├¡as ├ígiles y herramientas de gesti├│n de proyectos", "Portafolio en l├¡nea o GitHub m├ís robusto con proyectos documentados", "Conocimientos en testing y calidad de software", "Experiencia con servicios en la nube (AWS, Azure, Google Cloud)", "Completar la carrera de TSU para obtener el t├¡tulo oficial"]	["Desarrollador Junior Full-Stack", "Desarrollador Web Junior (PHP/Laravel)", "Desarrollador Frontend Junior (React)", "Desarrollador de Aplicaciones IoT Junior", "Programador Web Junior", "Desarrollador de Software Junior", "Practicante de Desarrollo de Software", "Desarrollador Junior de Sistemas de Gesti├│n", "T├®cnico Programador", "Asistente de Desarrollo de Software"]	completed		2025-11-25 19:58:38.932578+00	2025-11-25 19:58:38.931909+00	24.830787658691406	8	7
12	candidates/2025/11/MARTYCV.pdf	. \n.  \nCONTACTO  \n  BONETE 115 MORELIA 58880 MORELIA \nERANDENI    \n  4433358967    \n  marty5197148@gmail.com   \n  \nAPTITUDES  \nÔÇó Profesional en ventas  \nÔÇó Capacidad de organización  \nÔÇó Resolución de problemas  \nÔÇó Técnicas de venta  \nÔÇó Atención al cliente  \nÔÇó Habilidades sociales  \nÔÇó Responsabilidad en el trabajo  \nÔÇó Proactividad  \n MARTIN  AGUILAR FERREIRA  \n  \nProfesional altamente competente. Cuento con una probada trayectoria \nestableciendo mi visión empresarial y liderando la ejecución de estrategias \npara optimizar  procedimientos operativos y maximizar los resultados \nfinancieros.  \nCuento con sólida experiencia en ventas y liderazgo  gerencial . Ventas por Call \nCenter.  Me oriento a la dirección eficiente de las operaciones diarias y a liderar \nla estrategia empresarial, supervisando todas las funciones y garantizando el \ncumplimiento de los objetivos fijados.  \n \nFORMACI├ôN  \nLicenciatura en Administración de Empresas  : \n  03/2005 - 05/2009   \nInstituto Tecnológico de Morelia - Morelia, MIC   \nEspecialidad  en Desarrollo Empresarial y de Negocios  :  \n  03/2006 - 09/2009   \nINSTITUTO TECNOLOGICO DE MORELIA  - Morelia, MIC H. \n  \nHISTORIAL LABORAL  \n \nGerente                                                                                                                                        actual  \nPMM Mensajería   \nCoordinar  personal  \nEncargado del CEDIS Morelia  \nLlevar la contabilidad y supervisor la logística del CEDIS.  \nIncrementar las ventas y relación comercial  \nContratación de personal.   \n \nConsultor empresarial   Freelancer  \nConsultoria Uribe SA de CV                                                                                        05/2024 _ 12/20 24 \n \nÔÇó Analizar la situación de la empresa  \nÔÇó Evaluar el rendimiento de los colaboradores  \nÔÇó Identificar oportunidades de mejora  \nÔÇó Proponer soluciones concretas  \nÔÇó Establecer un plan  \n \n \nEJECUTIVO PYME EMPRESARIAL   11/2023 - 04/2024   \nBANREGIO  - MORELIA, MORELIA   \nÔÇó Colocación de préstamos  empresariales de alta gama . \nÔÇó Prospección de nuevos mercados  \nÔÇó Atención y servicio al cliente.  \nÔÇó Resolución de problemas y atención a incidencias.  \nÔÇó Coordinación y planificación de reuniones.  \nÔÇó Colaboración con los diferentes departamentos de la empresa.  \n \nCajas, Subgerente, Ejecutivo PYME, Ejecutivo SR.   Gerente  03/2000 - 07/2023   \nScotiabank - Morelia, Michoac├ín   \nÔÇó Gerente  \nÔÇó Ejecutivo de ventas  \nÔÇó Venta de seguros, auto, personales, vida PYME ,   \n\n. \n. ÔÇó Ventas por Call Center  \nÔÇó Capacitar personal  \nÔÇó Asesoría a clientes PYME Cash Magnament . \nÔÇó Supervisión del personal y promoción de un ambiente de trabajo positivo.  \nÔÇó Atención a clientes y proveedores, gestionando solicitudes, dudas y \nreclamaciones.  \nÔÇó Guiar y motivar a tu equipo hacia metas comunes.  \n \nCOORDINADOR DE PREVENTA  03/1998 - 02/2000   \nGRUPO AGA  - MORELIA, MORELIA   \nÔÇó Coordinador de preventa en campo  \nÔÇó Liderar la unidad que est├í a su cargo.  \nÔÇó Distribuir los vehículos.  \nÔÇó Controlar y aprobar la salida de vehículos.  \nÔÇó Controlar los descansos y permisos de los conductores. .  \nJEFE DE RUTAS   02/1996 - 03/1998   \nCOCA COLA FEMSA  - Morelia, Morelia   \nÔÇó Conocimientos sólidos en logística y gestión de transporte.  \nÔÇó Habilidad para planificar y coordinar actividades de transporte.  \nÔÇó Capacidad para trabajar con precisión y atención al detalle.  \nÔÇó Habilidad para resolver problemas y tomar decisiones r├ípidas.  \nÔÇó Cumplir los objetivos establecidos.  \n CAPTURISTA DE DATOS, CAJERO UNIVERSAL, OPERADOR CONTABLE   09/1990 \n- 10/1995   \nBBVA MORELIA ,  \nÔÇó Captura del cobro inmediato.  \nÔÇó Intercambio de cheques en c├ímara  de compensación . \nÔÇó Atención  a clientes  en ventanilla  \nÔÇó Recuento y manejo de efectivo  \nÔÇó Cumplir los objetivos establecidos.  \n  \nIDIOMAS  \nInglés :  B2  \n \nIntermedio avanzado  \n \n   \n  \n.	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B2 - Intermedio Avanzado", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Administraci├│n de Empresas", "institucion": "Instituto Tecnol├│gico de Morelia", "anio_graduacion": "2009"}, {"nivel": "Especialidad", "carrera": "Desarrollo Empresarial y de Negocios", "institucion": "Instituto Tecnol├│gico de Morelia", "anio_graduacion": "2009"}], "fortalezas": ["Amplia experiencia en gesti├│n bancaria y ventas empresariales (23 a├▒os en Scotiabank)", "Capacidad de liderazgo demostrada en m├║ltiples industrias", "Versatilidad profesional con experiencia en log├¡stica, consultor├¡a y operaciones", "Habilidades comerciales s├│lidas con enfoque en sector PYME", "Experiencia en transformaci├│n y optimizaci├│n de procesos", "Capacidad para capacitar y desarrollar equipos", "Conocimientos integrales desde operaciones hasta gerencia estrat├®gica"], "areas_de_mejora": ["Actualizaci├│n en certificaciones profesionales espec├¡ficas del sector", "Mejora del nivel de ingl├®s a avanzado o biling├╝e para mayores oportunidades", "Incorporaci├│n de certificaciones en metodolog├¡as ├ígiles o gesti├│n de proyectos", "Formaci├│n en herramientas digitales y tecnolog├¡a financiera (FinTech)", "Especializaci├│n en transformaci├│n digital empresarial"], "certificaciones": [], "datos_personales": {"email": "marty5197148@gmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4433358967", "nombre_completo": "Martin Aguilar Ferreira"}, "experiencia_laboral": [{"logros": ["Incremento de ventas y relaciones comerciales", "Gesti├│n integral de CEDIS", "Contrataci├│n y supervisi├│n de personal"], "puesto": "Gerente", "empresa": "PMM Mensajer├¡a", "periodo": "Actual", "descripcion": "Coordinaci├│n de personal, encargado del CEDIS Morelia, contabilidad y supervisi├│n log├¡stica"}, {"logros": ["Evaluaci├│n de rendimiento de colaboradores", "Identificaci├│n de oportunidades de mejora", "Establecimiento de planes estrat├®gicos"], "puesto": "Consultor Empresarial Freelancer", "empresa": "Consultoria Uribe SA de CV", "periodo": "05/2024 - 12/2024", "descripcion": "An├ílisis empresarial y propuesta de soluciones estrat├®gicas"}, {"logros": ["Prospecci├│n de nuevos mercados", "Coordinaci├│n y planificaci├│n de reuniones empresariales", "Colaboraci├│n interdepartamental"], "puesto": "Ejecutivo PYME Empresarial", "empresa": "Banregio", "periodo": "11/2023 - 04/2024", "descripcion": "Colocaci├│n de pr├®stamos empresariales de alta gama y atenci├│n a clientes"}, {"logros": ["Ventas de seguros (auto, personales, vida, PYME)", "Ventas por Call Center", "Capacitaci├│n de personal", "Asesor├¡a a clientes PYME Cash Management", "Supervisi├│n de personal y promoci├│n de ambiente laboral positivo"], "puesto": "Gerente / Ejecutivo SR / Ejecutivo PYME / Subgerente / Cajas", "empresa": "Scotiabank", "periodo": "03/2000 - 07/2023", "descripcion": "M├║ltiples posiciones en ventas, gesti├│n y liderazgo bancario"}, {"logros": ["Liderazgo de unidad operativa", "Control y distribuci├│n de veh├¡culos", "Gesti├│n de personal y conductores"], "puesto": "Coordinador de Preventa", "empresa": "Grupo AGA", "periodo": "03/1998 - 02/2000", "descripcion": "Coordinaci├│n de preventa en campo y gesti├│n de flota vehicular"}, {"logros": ["Planificaci├│n y coordinaci├│n de actividades de transporte", "Cumplimiento de objetivos operativos", "Resoluci├│n de problemas log├¡sticos"], "puesto": "Jefe de Rutas", "empresa": "Coca Cola FEMSA", "periodo": "02/1996 - 03/1998", "descripcion": "Gesti├│n log├¡stica y coordinaci├│n de transporte"}, {"logros": ["Captura de cobro inmediato", "Intercambio de cheques en c├ímara de compensaci├│n", "Cumplimiento de objetivos establecidos"], "puesto": "Capturista de Datos / Cajero Universal / Operador Contable", "empresa": "BBVA Morelia", "periodo": "09/1990 - 10/1995", "descripcion": "Operaciones bancarias, atenci├│n al cliente y manejo de efectivo"}], "habilidades_blandas": ["Liderazgo", "Capacidad de organizaci├│n", "Resoluci├│n de problemas", "Atenci├│n al cliente", "Habilidades sociales", "Responsabilidad en el trabajo", "Proactividad", "T├®cnicas de venta", "Capacitaci├│n de personal", "Motivaci├│n de equipos", "Planificaci├│n estrat├®gica"], "resumen_profesional": "Profesional altamente competente con m├ís de 34 a├▒os de experiencia en gesti├│n empresarial, ventas, liderazgo y operaciones. Trayectoria s├│lida en el sector bancario (23 a├▒os), log├¡stica y actualmente en mensajer├¡a. Especializado en ventas PYME, gesti├│n de equipos, optimizaci├│n de operaciones y estrategia comercial. Experiencia comprobada en incremento de ventas, liderazgo de equipos multidisciplinarios y gesti├│n de centros de distribuci├│n. Formaci├│n en Administraci├│n de Empresas con especialidad en Desarrollo Empresarial y de Negocios.", "habilidades_tecnicas": ["Ventas por Call Center", "Cash Management", "Gesti├│n de CEDIS", "Log├¡stica y distribuci├│n", "Colocaci├│n de pr├®stamos empresariales", "Contabilidad", "Operaciones bancarias", "Gesti├│n de transporte", "Consultor├¡a empresarial"], "posiciones_recomendadas": ["Gerente de Operaciones", "Gerente Comercial", "Director de Ventas PYME", "Gerente de Sucursal Bancaria", "Consultor de Negocios Senior", "Gerente de Desarrollo Empresarial", "Director de CEDIS / Centro de Distribuci├│n", "Gerente Regional de Ventas", "Gerente de Relaciones Empresariales", "Director de Operaciones Log├¡sticas"], "a├▒os_experiencia_total": 34}	Profesional altamente competente con más de 34 años de experiencia en gestión empresarial, ventas, liderazgo y operaciones. Trayectoria sólida en el sector bancario (23 años), logística y actualmente en mensajería. Especializado en ventas PYME, gestión de equipos, optimización de operaciones y estrategia comercial. Experiencia comprobada en incremento de ventas, liderazgo de equipos multidisciplinarios y gestión de centros de distribución. Formación en Administración de Empresas con especialidad en Desarrollo Empresarial y de Negocios.	["Amplia experiencia en gesti├│n bancaria y ventas empresariales (23 a├▒os en Scotiabank)", "Capacidad de liderazgo demostrada en m├║ltiples industrias", "Versatilidad profesional con experiencia en log├¡stica, consultor├¡a y operaciones", "Habilidades comerciales s├│lidas con enfoque en sector PYME", "Experiencia en transformaci├│n y optimizaci├│n de procesos", "Capacidad para capacitar y desarrollar equipos", "Conocimientos integrales desde operaciones hasta gerencia estrat├®gica"]	["Actualizaci├│n en certificaciones profesionales espec├¡ficas del sector", "Mejora del nivel de ingl├®s a avanzado o biling├╝e para mayores oportunidades", "Incorporaci├│n de certificaciones en metodolog├¡as ├ígiles o gesti├│n de proyectos", "Formaci├│n en herramientas digitales y tecnolog├¡a financiera (FinTech)", "Especializaci├│n en transformaci├│n digital empresarial"]	["Gerente de Operaciones", "Gerente Comercial", "Director de Ventas PYME", "Gerente de Sucursal Bancaria", "Consultor de Negocios Senior", "Gerente de Desarrollo Empresarial", "Director de CEDIS / Centro de Distribuci├│n", "Gerente Regional de Ventas", "Gerente de Relaciones Empresariales", "Director de Operaciones Log├¡sticas"]	completed		2025-11-26 23:27:32.070627+00	2025-11-26 23:27:32.069961+00	28.13665246963501	13	7
\.


--
-- Data for Name: ai_services_profilegeneration; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ai_services_profilegeneration (id, meeting_transcription, additional_notes, generated_profile_data, status, error_message, created_at, completed_at, processing_time, created_by_id, profile_id) FROM stdin;
\.


--
-- Data for Name: auth_group; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_group (id, name) FROM stdin;
\.


--
-- Data for Name: auth_group_permissions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_group_permissions (id, group_id, permission_id) FROM stdin;
\.


--
-- Data for Name: auth_permission; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_permission (id, name, content_type_id, codename) FROM stdin;
1	Can add log entry	1	add_logentry
2	Can change log entry	1	change_logentry
3	Can delete log entry	1	delete_logentry
4	Can view log entry	1	view_logentry
5	Can add permission	2	add_permission
6	Can change permission	2	change_permission
7	Can delete permission	2	delete_permission
8	Can view permission	2	view_permission
9	Can add group	3	add_group
10	Can change group	3	change_group
11	Can delete group	3	delete_group
12	Can view group	3	view_group
13	Can add content type	4	add_contenttype
14	Can change content type	4	change_contenttype
15	Can delete content type	4	delete_contenttype
16	Can view content type	4	view_contenttype
17	Can add session	5	add_session
18	Can change session	5	change_session
19	Can delete session	5	delete_session
20	Can view session	5	view_session
21	Can add crontab	6	add_crontabschedule
22	Can change crontab	6	change_crontabschedule
23	Can delete crontab	6	delete_crontabschedule
24	Can view crontab	6	view_crontabschedule
25	Can add interval	7	add_intervalschedule
26	Can change interval	7	change_intervalschedule
27	Can delete interval	7	delete_intervalschedule
28	Can view interval	7	view_intervalschedule
29	Can add periodic task	8	add_periodictask
30	Can change periodic task	8	change_periodictask
31	Can delete periodic task	8	delete_periodictask
32	Can view periodic task	8	view_periodictask
33	Can add periodic tasks	9	add_periodictasks
34	Can change periodic tasks	9	change_periodictasks
35	Can delete periodic tasks	9	delete_periodictasks
36	Can view periodic tasks	9	view_periodictasks
37	Can add solar event	10	add_solarschedule
38	Can change solar event	10	change_solarschedule
39	Can delete solar event	10	delete_solarschedule
40	Can view solar event	10	view_solarschedule
41	Can add clocked	11	add_clockedschedule
42	Can change clocked	11	change_clockedschedule
43	Can delete clocked	11	delete_clockedschedule
44	Can view clocked	11	view_clockedschedule
45	Can add task result	12	add_taskresult
46	Can change task result	12	change_taskresult
47	Can delete task result	12	delete_taskresult
48	Can view task result	12	view_taskresult
49	Can add chord counter	13	add_chordcounter
50	Can change chord counter	13	change_chordcounter
51	Can delete chord counter	13	delete_chordcounter
52	Can view chord counter	13	view_chordcounter
53	Can add group result	14	add_groupresult
54	Can change group result	14	change_groupresult
55	Can delete group result	14	delete_groupresult
56	Can view group result	14	view_groupresult
57	Can add Usuario	15	add_user
58	Can change Usuario	15	change_user
59	Can delete Usuario	15	delete_user
60	Can view Usuario	15	view_user
61	Can add Actividad de Usuario	16	add_useractivity
62	Can change Actividad de Usuario	16	change_useractivity
63	Can delete Actividad de Usuario	16	delete_useractivity
64	Can view Actividad de Usuario	16	view_useractivity
65	Can add Cliente	17	add_client
66	Can change Cliente	17	change_client
67	Can delete Cliente	17	delete_client
68	Can view Cliente	17	view_client
69	Can add Contacto	18	add_contactperson
70	Can change Contacto	18	change_contactperson
71	Can delete Contacto	18	delete_contactperson
72	Can view Contacto	18	view_contactperson
73	Can add Perfil de Reclutamiento	19	add_profile
74	Can change Perfil de Reclutamiento	19	change_profile
75	Can delete Perfil de Reclutamiento	19	delete_profile
76	Can view Perfil de Reclutamiento	19	view_profile
77	Can add Documento del Perfil	20	add_profiledocument
78	Can change Documento del Perfil	20	change_profiledocument
79	Can delete Documento del Perfil	20	delete_profiledocument
80	Can view Documento del Perfil	20	view_profiledocument
81	Can add Historial de Estado	21	add_profilestatushistory
82	Can change Historial de Estado	21	change_profilestatushistory
83	Can delete Historial de Estado	21	delete_profilestatushistory
84	Can view Historial de Estado	21	view_profilestatushistory
85	Can add Candidato	22	add_candidate
86	Can change Candidato	22	change_candidate
87	Can delete Candidato	22	delete_candidate
88	Can view Candidato	22	view_candidate
89	Can add Documento del Candidato	23	add_candidatedocument
90	Can change Documento del Candidato	23	change_candidatedocument
91	Can delete Documento del Candidato	23	delete_candidatedocument
92	Can view Documento del Candidato	23	view_candidatedocument
93	Can add Nota del Candidato	24	add_candidatenote
94	Can change Nota del Candidato	24	change_candidatenote
95	Can delete Nota del Candidato	24	delete_candidatenote
96	Can view Nota del Candidato	24	view_candidatenote
101	Can add Historial de Estado del Candidato	26	add_candidatestatushistory
102	Can change Historial de Estado del Candidato	26	change_candidatestatushistory
103	Can delete Historial de Estado del Candidato	26	delete_candidatestatushistory
104	Can view Historial de Estado del Candidato	26	view_candidatestatushistory
109	Can add Plantilla de Prompt	28	add_aiprompttemplate
110	Can change Plantilla de Prompt	28	change_aiprompttemplate
111	Can delete Plantilla de Prompt	28	delete_aiprompttemplate
112	Can view Plantilla de Prompt	28	view_aiprompttemplate
113	Can add Análisis de IA	29	add_aianalysishistory
114	Can change Análisis de IA	29	change_aianalysishistory
115	Can delete Análisis de IA	29	delete_aianalysishistory
116	Can view Análisis de IA	29	view_aianalysishistory
117	Can add ai log	30	add_ailog
118	Can change ai log	30	change_ailog
119	Can delete ai log	30	delete_ailog
120	Can view ai log	30	view_ailog
121	Can add candidate profile matching	31	add_candidateprofilematching
122	Can change candidate profile matching	31	change_candidateprofilematching
123	Can delete candidate profile matching	31	delete_candidateprofilematching
124	Can view candidate profile matching	31	view_candidateprofilematching
125	Can add cv analysis	32	add_cvanalysis
126	Can change cv analysis	32	change_cvanalysis
127	Can delete cv analysis	32	delete_cvanalysis
128	Can view cv analysis	32	view_cvanalysis
129	Can add profile generation	33	add_profilegeneration
130	Can change profile generation	33	change_profilegeneration
131	Can delete profile generation	33	delete_profilegeneration
132	Can view profile generation	33	view_profilegeneration
165	Can add log de email	42	add_emaillog
166	Can change log de email	42	change_emaillog
167	Can delete log de email	42	delete_emaillog
168	Can view log de email	42	view_emaillog
173	Can add Plantilla de Documento	44	add_documenttemplate
174	Can change Plantilla de Documento	44	change_documenttemplate
175	Can delete Plantilla de Documento	44	delete_documenttemplate
176	Can view Plantilla de Documento	44	view_documenttemplate
177	Can add Documento Generado	45	add_generateddocument
178	Can change Documento Generado	45	change_generateddocument
179	Can delete Documento Generado	45	delete_generateddocument
180	Can view Documento Generado	45	view_generateddocument
181	Can add Log de Documento	46	add_documentlog
182	Can change Log de Documento	46	change_documentlog
183	Can delete Log de Documento	46	delete_documentlog
184	Can view Log de Documento	46	view_documentlog
185	Can add Carga Masiva de CVs	47	add_bulkcvupload
186	Can change Carga Masiva de CVs	47	change_bulkcvupload
187	Can delete Carga Masiva de CVs	47	delete_bulkcvupload
188	Can view Carga Masiva de CVs	47	view_bulkcvupload
97	Can add Aplicación de Candidato	25	add_candidateprofile
98	Can change Aplicación de Candidato	25	change_candidateprofile
99	Can delete Aplicación de Candidato	25	delete_candidateprofile
100	Can view Aplicación de Candidato	25	view_candidateprofile
105	Can add Configuración de IA	27	add_aiconfiguration
106	Can change Configuración de IA	27	change_aiconfiguration
107	Can delete Configuración de IA	27	delete_aiconfiguration
108	Can view Configuración de IA	27	view_aiconfiguration
133	Can add evaluación de candidato	34	add_candidateevaluation
134	Can change evaluación de candidato	34	change_candidateevaluation
135	Can delete evaluación de candidato	34	delete_candidateevaluation
136	Can view evaluación de candidato	34	view_candidateevaluation
137	Can add comentario de evaluación	35	add_evaluationcomment
138	Can change comentario de evaluación	35	change_evaluationcomment
139	Can delete comentario de evaluación	35	delete_evaluationcomment
140	Can view comentario de evaluación	35	view_evaluationcomment
141	Can add plantilla de evaluación	36	add_evaluationtemplate
142	Can change plantilla de evaluación	36	change_evaluationtemplate
143	Can delete plantilla de evaluación	36	delete_evaluationtemplate
144	Can view plantilla de evaluación	36	view_evaluationtemplate
145	Can add pregunta de evaluación	37	add_evaluationquestion
146	Can change pregunta de evaluación	37	change_evaluationquestion
147	Can delete pregunta de evaluación	37	delete_evaluationquestion
148	Can view pregunta de evaluación	37	view_evaluationquestion
149	Can add respuesta de evaluación	38	add_evaluationanswer
150	Can change respuesta de evaluación	38	change_evaluationanswer
151	Can delete respuesta de evaluación	38	delete_evaluationanswer
152	Can view respuesta de evaluación	38	view_evaluationanswer
153	Can add preferencia de notificación	39	add_notificationpreference
154	Can change preferencia de notificación	39	change_notificationpreference
155	Can delete preferencia de notificación	39	delete_notificationpreference
156	Can view preferencia de notificación	39	view_notificationpreference
157	Can add plantilla de notificación	40	add_notificationtemplate
158	Can change plantilla de notificación	40	change_notificationtemplate
159	Can delete plantilla de notificación	40	delete_notificationtemplate
160	Can view plantilla de notificación	40	view_notificationtemplate
161	Can add notificación	41	add_notification
162	Can change notificación	41	change_notification
163	Can delete notificación	41	delete_notification
164	Can view notificación	41	view_notification
169	Can add Sección de Documento	43	add_documentsection
170	Can change Sección de Documento	43	change_documentsection
171	Can delete Sección de Documento	43	delete_documentsection
172	Can view Sección de Documento	43	view_documentsection
189	Can add Shared Link	48	add_sharedlink
190	Can change Shared Link	48	change_sharedlink
191	Can delete Shared Link	48	delete_sharedlink
192	Can view Shared Link	48	view_sharedlink
193	Can add Link de Documentos Compartido	49	add_documentsharelink
194	Can change Link de Documentos Compartido	49	change_documentsharelink
195	Can delete Link de Documentos Compartido	49	delete_documentsharelink
196	Can view Link de Documentos Compartido	49	view_documentsharelink
197	Can add Respaldo	50	add_backuplog
198	Can change Respaldo	50	change_backuplog
199	Can delete Respaldo	50	delete_backuplog
200	Can view Respaldo	50	view_backuplog
\.


--
-- Data for Name: candidates_candidate; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.candidates_candidate (id, first_name, last_name, email, phone, alternative_phone, city, state, country, address, current_position, current_company, years_of_experience, education_level, university, degree, skills, languages, certifications, salary_expectation_min, salary_expectation_max, salary_currency, status, source, ai_summary, ai_match_score, ai_analysis, internal_notes, available_from, notice_period_days, linkedin_url, portfolio_url, github_url, created_at, updated_at, assigned_to_id, created_by_id) FROM stdin;
9	Julian	Cortes Rodriguez	cortesfr2013@gmail.com	4251404837		Morelia	Michoacán	México		Coordinador de oficinas en desarrollo	Qualitas Compañía de Seguros	11	Licenciatura			["Administraci├│n Financiera", "Riesgo Financiero", "Comercio Exterior", "Gesti├│n de Ventas", "Coordinaci├│n de Oficinas", "Servicios Financieros"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-25 19:26:27.199742+00	2026-02-09 08:46:05.322564+00	\N	7
5	Mario	Israel Cruz González	mario.isr_03@hotmail.com	4434738028		Morelia	Michoacán	México		Jefe de servicio	Inter-con S.A. de CV.	19	Primaria			["Windows", "Microsoft Word", "Excel", "Internet", "Outlook", "PowerPoint", "Protecci├│n patrimonial", "Seguridad industrial", "Primeros auxilios", "Manejo de hidrantes", "Evacuaci├│n de personal", "Productos financieros", "Operaciones bancarias"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-25 17:48:58.671103+00	2026-02-09 08:46:05.347848+00	\N	1
11	Eliezer	Godinez Ramos	eliezer.godinezr@gmail.com	(452) 100 1994		Torreón	Coahuila	México		Gerente Divisional de Operaciones/Comercial	Unimex Digital SA de CV	9	Maestría			["Sistema Intelisis", "Manejo de KPI's", "Excel avanzado", "CRM y ERP", "Implementaci├│n de ERP", "WMS", "Office avanzado", "Contpaq", "Contabilidad y Finanzas", "An├ílisis e interpretaci├│n de estados financieros", "Elaboraci├│n de presupuestos", "Manejo de valores y efectivo", "Sistema de gesti├│n", "Herramientas de e-commerce", "ThinkCell", "Ticketing", "Planogramas", "Control de inventarios", "Administraci├│n de Fondos de Inversi├│n", "Certificaci├│n AMIB 3", "Bur├│ de cr├®dito", "Cr├®ditos empresariales y grupales", "Arrendamiento puro", "Productos financieros", "Microfinanzas SOFOM", "Marcos regulatorios CNBV y CONDUSEF"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico-Conversacional", "idioma": "Ingl├®s"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-26 23:25:32.907759+00	2025-11-26 23:25:32.907786+00	\N	7
4	Guillermo	Miguel García Manzo	ggarciama76@gmail.com	3312945542		Zamora	Michoacán	México		Gerente Regional Comercial	Presico	18	Licenciatura			["Administraci├│n de cartera de 400 millones de pesos", "Cr├®dito y cobranza", "Planeaci├│n estrat├®gica", "Operaciones de cr├®dito", "Operaciones y ventas", "Seguimiento y control", "EDI (Electronic Data Interchange)", "Gesti├│n de juicios mercantiles", "An├ílisis de cr├®dito"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Intermedio", "idioma": "Ingl├®s"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-25 17:48:29.196227+00	2026-02-09 08:46:05.353291+00	\N	1
2	Alheli	Rojas Romero	ale.rom@empresa.com	712 1103 230	1234567890	Toluca	México	México	52179 San Jerónimo Chicahualco, Estado de México	Ing Quimica	Tecnológico de Toluca	5	Licenciatura	Tecnológico de Toluca	Ingeniería en Química	["Asertiva", "Responsable", "Resiliente", "Puntual", "Autodidacta"]	["Ingles (Intermedio)"]	["Curso de Actuaci├│n 2021-2023"]	12000.00	16000.00	MXN	new	Facebook		\N	{}	La inteligencia es la capacidad de cambiar el rumbo de las cosas con los recurso que se tienen.	2025-11-27	1				2025-11-21 22:10:59.796193+00	2026-02-09 09:31:07.580305+00	\N	7
7	Sonia	Martinez Hernandez	sonic_mh@hotmail.com	55 4378-9139		Morelia	Michoacán	México		Gerente Jr de Marketing	Capillas Señoriales	20	Licenciatura			["Estrategia de marca", "Desarrollo de campa├▒as publicitarias", "Activaciones BTL", "Gesti├│n de productos", "Category Management", "Merchandising", "Trade Marketing", "Investigaci├│n de mercados", "Gesti├│n de presupuestos", "ORACLE", "MS Office", "SAP", "An├ílisis de competencia", "Plan de medios", "Material POP", "Forecast", "Procesos de importaci├│n", "Negociaci├│n con licencias", "Royalty Reports"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Avanzado", "idioma": "Ingl├®s"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-25 17:54:14.931539+00	2026-02-09 09:31:07.61433+00	\N	7
13	Martin	Aguilar Ferreira	marty5197148@gmail.com	4433358967		Morelia	Michoacán	México		Gerente	PMM Mensajería	34	Licenciatura			["Ventas por Call Center", "Cash Management", "Gesti├│n de CEDIS", "Log├¡stica y distribuci├│n", "Colocaci├│n de pr├®stamos empresariales", "Contabilidad", "Operaciones bancarias", "Gesti├│n de transporte", "Consultor├¡a empresarial"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B2 - Intermedio Avanzado", "idioma": "Ingl├®s"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-26 23:27:32.060003+00	2026-02-09 08:46:05.311903+00	\N	7
12	Joel	Iván Núñez Gutiérrez	ivanunezg@icloud.com	(479) 208 2874		León	Guanajuato	México		Director General	Crediexpress (Casa de Empeño)	25	Licenciatura			["Gesti├│n de P&L", "Administraci├│n de operaciones", "Implementaci├│n de sistemas de calidad ISO 9001-2015", "An├ílisis financiero", "Gesti├│n de cr├®dito y cobranza", "Dise├▒o de KPI's y m├®tricas", "Control de costos", "Desarrollo de productos financieros", "Paqueter├¡a Office", "Dise├▒o WEB", "CRM", "ERP", "Desarrollo de modelos de negocio", "Expansi├│n y apertura de sucursales", "Optimizaci├│n de procesos", "An├ílisis de datos y reporting"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Intermedio (lectura 80%, escritura 60%, escucha 60%, hablado 30%)", "idioma": "Ingl├®s"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-26 23:26:37.549342+00	2026-02-09 09:31:07.64912+00	\N	7
3	Alejandro	García Manzano	applemild@gmail.com	+52 55 3664 3986		Tultitlán	Estado de México	México		Product Manager México & LATAM	Eaton GEIS	13	Licenciatura			["Product lifecycle management y creaci├│n de roadmaps", "An├ílisis de datos y visualizaci├│n en Power BI", "An├ílisis de competencia y segmentaci├│n de clientes", "Desarrollo de nuevos productos (NPD)", "Metodolog├¡as tradicionales y agile-scrum", "Estrategias de precios y optimizaci├│n de m├írgenes", "Excel avanzado", "Jira para seguimiento de tareas", "SAP y Salesforce", "Conocimiento de regulaciones el├®ctricas y certificaciones", "Dise├▒o e ingenier├¡a de proyectos de iluminaci├│n", "Sistemas de energ├¡a solar PV", "Gesti├│n de forecast y SIOP"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Avanzado", "idioma": "Ingl├®s"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-25 17:47:59.69712+00	2026-02-09 09:31:07.590936+00	\N	1
6	Luis	Mauricio Nava Díaz	lumanadi@hotmail.com	4433113149		Morelia	Michoacán	México		Director de Sucursal	Banorte - Banco Mercantil del Norte	14	Licenciatura			["Windows", "MS Office (Word, Excel, Power Point, Outlook)", "Sistemas operativos bancarios (CREA, APOLO, DIANA, ALTAMIRA)", "An├ílisis de cr├®dito", "Colocaci├│n de productos financieros", "Gesti├│n de cartera vencida", "Productos digitales bancarios"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-25 17:53:28.563512+00	2026-02-09 09:31:07.604109+00	\N	7
8	Leonardo	Albert Hernández Melchor	leonardohm1904@gmail.com	720 429 2027		Toluca	México	México		Desarrollador Web	Proyecto Académico	1	Técnico			["PHP", "Laravel", "React", "JavaScript", "Vite", "Bases de datos SQL", "Bases de datos NoSQL", "Desarrollo Web", "IoT (Internet of Things)", "Control de Versiones", "Gesti├│n de Bases de Datos", "Normas y est├índares de dise├▒o", "Documentaci├│n"]	[{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico", "idioma": "Ingl├®s"}]	[]	\N	\N	MXN	new			\N	{}		\N	\N				2025-11-25 17:54:40.779895+00	2026-02-09 09:31:07.625566+00	\N	7
\.


--
-- Data for Name: candidates_candidatedocument; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.candidates_candidatedocument (id, document_type, file, original_filename, description, ai_extracted_text, ai_parsed_data, uploaded_at, candidate_id, uploaded_by_id) FROM stdin;
1	cv	candidates/2025/11/Alejandro_Garcia_Manzano_CV_2025_ENG_V2.pdf	Alejandro_Garcia_Manzano_CV_2025_ENG_V2.pdf	CV cargado masivamente - Alejandro_Garcia_Manzano_CV_2025_ENG_V2.pdf	P├ígina 1 de 2 \n Alejandro García Manzano   \nCima 16,  Izcalli San Pablo, Tultitl├ín  \nEstado de México  \nT: (+52) 55 3664 3986  \nE: applemild@gmail.com  \n \n \nProfile.  \n \nElectrical engineer passionate about innovation with 5+ years of experience in \nmanaging and developing electrical products for the industry. Successfully designed \nand executed product go-to-market strategies aligned with business objectives. \nManaged comple te product lifecycle including roadmaps, launches, and \nenhancements, prioritizing customer needs. Conducted market and competitive \nanalyses to identify growth opportunities and make data -driven decisions. \nConsistently exceeded profitability and revenue goa ls. Actively led cross -functional \nteams to ensure effective strategy execution and business sustainability.  \n  \n \nEducation.  \n \nElectrical & Electronics Engineering  \nUniversidad Nacional Autónoma de México  \n2004  -  2009  \n \nHard Skills.  \n \n´éÀ Product lifecycle m anagement and  \nroadmap creation . \n \n´éÀ Data analysis, visualization and deriving in \nactionable insights.  \n \n´éÀ Expertise in competitor analysis, customer \nsegmentation an d industry trends \nidentification.  \n \n´éÀ Ideation, prototyping, and market launch \nstrategies for new products.  \n \n´éÀ Traditional and agile -scrum methodologies.  \n \n´éÀ Pricing strategies, profit margin \noptimization, and cost analysis.  \n \n´éÀ Advance proficiency in excel and Power BI.  \n \n´éÀ Hands -on experience with Jira for task \ntracking and project execution . \n \n´éÀ SAP &  Salesforce for resource planning and \ncustomer relationship management.  \n \n´éÀ Depth knowledge of electrical regulations \nand product certification process.  \n \n \n \n  \nProfessional Experience.  \n \nProduct Manager México & LATAM  \nEaton GEIS  | 2019  -  2024  \n \n´éÀ Managed a $62  MUSD product portfolio, driving profitability and \nstrategic growth across multiple markets . \n \n´éÀ Spearheaded growth i nitiatives by defining KPIs, sales goals, and \nregional strategies, resulting in increased market penetration.  \n \n´éÀ Developed a unified pricing strategy for Mexi co and South America, \nachieving an 8% revenue increase . \n \n´éÀ Led New Product Development (NPD) initiatives, collaborating with \nengineering to launch 4 new products, contributing to the vit ality \nmetric and generating $3  MUSD in revenue.  \n \n´éÀ Directed the mark eting perspective for the Innovation Ideas Program, \nsecuring one patent and two IP filings over three years . \n \n´éÀ Improved demand forecast accur acy to 72% by implementing SIOP \nprocess enhancements aligned with industry benchmarks.  \n \n´éÀ Created a comprehensive playbook for t he Oil & Gas market, \noutlining market size, value propositions, and regional opportunities.  \n \n´éÀ Negotiated co st-effective vendor  agreements, achieving 8% -10% cost \nreductions while ensuring compliance with specifications and \ncertifications.  \n \nSaving Ener gy Project Engineer  \nPanasonic  | 2016  -  2019   \n \n´éÀ Developed an LED lighting fixtures portfolio for industrial applications \nthrough OEM partnerships, securing projects valued at $3  MMXN \nannually . \n \n´éÀ Headed  the design, engin eering, and execution of a $14  MMXN solar \nPV roadway lighting project, ensuring timely delivery and regulatory \ncompliance.  \n\nP├ígina 2 de 2 \n Alejandro García Manzano   \nCima 16,  Izcalli San Pablo, Tultitl├ín  \nEstado de México  \nT: (+52) 55 3664 3986  \nE: applemild@gmail.com  \n \n \nLanguage s. \n \n´éÀ Spanish  -  Native  Speaker \n \n´éÀ English  -  Advance  Proficiency \n \nSoft Skills.  \n \n´éÀ Leadership and collaboration to drive \ncross -functional projects.  \n \n´éÀ Strong communication skills for effective \nstakeholders engage and alignment.  \n \n´éÀ Strategic problem -solving and decision \nmaking, backed by data analysis.  \n \n´éÀ Negotiation to foster win -win partnerships \nand optimized results.  \n \n´éÀ Customer -focus mindset with commitment \nto understand ing and exceeding customer \nneeds.  \n \n´éÀ Adaptability and resilience in dynamic and \nfast-paced environments,  \n \n \n \n \n \n \n \n \n \n \n \n \nScan to view my LinkedIn profile  \n \n     \n \n  \n´éÀ Led design and coordination of lighting  studies , ensuring compliance \nwith Mexican standards and specific customer requirements.  \n \n´éÀ Managed on -site installation teams for LED lighting projects, \nincluding hiring, contracting, and coordinating solution integrators.  \n \n´éÀ Designed and implemented 7 remote energy monitoring projects, \nworth $1.2  MMXN, optimizing energy management systems for \nindustrial applications.  \n \nProduct Manager Jr  \nHavells México (Now Lumiance)  | 2012 -201 6 \n \n´éÀ Built  along R+D, a competitive lighting solution portfolio and executed \ngo-to-market strategies for HID and LFL lamps.  \n \n´éÀ Defined product mix, pricing strategies, and channel segmentation, \ndriving increased market penetration.  \n \n´éÀ Monitored KPIs and led cross -functional efforts to meet revenue and \nprofitability targets.  \n \n´éÀ Managed product lifecycle and localized glob al roadmaps, ensuring \ncompliance with Mexican regulations and market needs.  \n \n´éÀ Optimized demand forecasts and inventory management to prevent \nstock outs  and improve supply chain efficiency.  \n \n´éÀ Negotiated cost -effective agreements with global vendors, \nbalancing profitability and competitive pricing.  \n \n´éÀ Ensured reg ulatory compliance by coordinating product testing with \naccredited laboratories (ANCE/NYSE), strengthening market \npositioning.  \n \nMarketing Intern  \nHavells México (Now Lumiance)  | 2011 -2012  \n \n´éÀ Conducted market analysis to identif y trends, pricing strategies, and \ngrowth opportunities.  \n \n´éÀ Designed interactive reports and dashboards to track sales \nperformance and market insights.  \n \n´éÀ Created and reviewed technical documentation, datasheets, and \ncatalogs for commercial and promotional us age. \n \n´éÀ Delivered technical and commercial training for sales teams, \ndistributors, lighting designers, and OEM partners.  \n \n´éÀ Coordinat ed vendor activities for marketing assets, events, and trade \nshows, enhancing brand visibility.	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Avanzado", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Ingenier├¡a El├®ctrica y Electr├│nica", "institucion": "Universidad Nacional Aut├│noma de M├®xico", "anio_graduacion": "2009"}], "fortalezas": ["Gesti├│n exitosa de portafolios de alto valor con impacto directo en P&L", "Capacidad comprobada para generar crecimiento de ingresos (8% incremento en revenue)", "Experiencia s├│lida en desarrollo e innovaci├│n de productos (4 lanzamientos exitosos)", "Habilidades anal├¡ticas avanzadas con herramientas como Power BI y Excel", "Conocimiento t├®cnico profundo en ingenier├¡a el├®ctrica y regulaciones", "Experiencia internacional en mercados de LATAM", "Historial de mejora en eficiencia operacional (forecast accuracy 72%)", "Competencias en negociaci├│n logrando reducciones de costos significativas", "Versatilidad: experiencia desde pasant├¡as hasta posiciones senior de liderazgo"], "areas_de_mejora": ["No se mencionan certificaciones profesionales formales en Product Management", "Podr├¡a beneficiarse de certificaciones en metodolog├¡as Agile/Scrum formales", "No se menciona experiencia directa gestionando equipos (n├║mero de reportes directos)", "Experiencia principalmente concentrada en sector el├®ctrico/iluminaci├│n, podr├¡a diversificar industrias", "No se evidencian certificaciones en herramientas espec├¡ficas (Power BI, SAP, Salesforce)", "Falta evidencia de experiencia en marketing digital o e-commerce"], "certificaciones": [], "datos_personales": {"email": "applemild@gmail.com", "ciudad": "Tultitl├ín", "estado": "Estado de M├®xico", "telefono": "+52 55 3664 3986", "nombre_completo": "Alejandro Garc├¡a Manzano"}, "experiencia_laboral": [{"logros": ["Gestion├│ portafolio de productos valorado en $62 MUSD", "Desarroll├│ estrategia de precios unificada logrando 8% de incremento en ingresos", "Lider├│ NPD lanzando 4 nuevos productos generando $3 MUSD en ingresos", "Asegur├│ una patente y dos registros de propiedad intelectual", "Mejor├│ precisi├│n de forecast de demanda a 72%", "Negocio reducciones de costos del 8-10% con proveedores"], "puesto": "Product Manager M├®xico & LATAM", "empresa": "Eaton GEIS", "periodo": "2019 - 2024", "descripcion": "Gesti├│n de portafolio de productos de $62 MUSD, impulsando rentabilidad y crecimiento estrat├®gico en m├║ltiples mercados"}, {"logros": ["Desarroll├│ portafolio de luminarias LED asegurando proyectos de $3 MMXN anuales", "Dirigi├│ proyecto de iluminaci├│n solar PV por $14 MMXN cumpliendo tiempos y regulaciones", "Dise├▒├│ e implement├│ 7 proyectos de monitoreo remoto de energ├¡a por $1.2 MMXN", "Lider├│ estudios de iluminaci├│n asegurando cumplimiento con normas mexicanas"], "puesto": "Saving Energy Project Engineer", "empresa": "Panasonic", "periodo": "2016 - 2019", "descripcion": "Desarrollo de portafolio de luminarias LED para aplicaciones industriales y gesti├│n de proyectos de energ├¡a solar"}, {"logros": ["Construy├│ portafolio competitivo de soluciones de iluminaci├│n con R+D", "Defini├│ mix de productos, estrategias de precios y segmentaci├│n de canales", "Optimiz├│ forecasts de demanda y gesti├│n de inventario", "Negoci├│ acuerdos efectivos con proveedores globales", "Asegur├│ cumplimiento regulatorio coordinando pruebas con laboratorios acreditados"], "puesto": "Product Manager Jr", "empresa": "Havells M├®xico (Now Lumiance)", "periodo": "2012 - 2016", "descripcion": "Construcci├│n de portafolio competitivo de soluciones de iluminaci├│n y ejecuci├│n de estrategias go-to-market"}, {"logros": ["Realiz├│ an├ílisis de mercado identificando tendencias y oportunidades de crecimiento", "Dise├▒├│ reportes interactivos y dashboards para tracking de ventas", "Cre├│ documentaci├│n t├®cnica, datasheets y cat├ílogos", "Imparti├│ capacitaciones t├®cnicas y comerciales a equipos de ventas y distribuidores", "Coordin├│ actividades de proveedores para eventos y ferias comerciales"], "puesto": "Marketing Intern", "empresa": "Havells M├®xico (Now Lumiance)", "periodo": "2011 - 2012", "descripcion": "An├ílisis de mercado, creaci├│n de reportes interactivos y documentaci├│n t├®cnica"}], "habilidades_blandas": ["Liderazgo y colaboraci├│n en proyectos cross-funcionales", "Comunicaci├│n efectiva con stakeholders", "Resoluci├│n estrat├®gica de problemas basada en datos", "Negociaci├│n para crear alianzas ganar-ganar", "Mentalidad centrada en el cliente", "Adaptabilidad y resiliencia en entornos din├ímicos"], "resumen_profesional": "Ingeniero El├®ctrico con m├ís de 13 a├▒os de experiencia especializado en gesti├│n de productos y desarrollo de negocios en el sector el├®ctrico e iluminaci├│n. Experto en gesti├│n del ciclo de vida de productos con track record comprobado manejando portafolios multimillonarios ($62 MUSD). Historial s├│lido en lanzamiento de nuevos productos, optimizaci├│n de rentabilidad, y liderazgo de equipos cross-funcionales. Combina conocimiento t├®cnico profundo en ingenier├¡a el├®ctrica con habilidades comerciales estrat├®gicas, logrando incrementos consistentes en ingresos y penetraci├│n de mercado. Experiencia significativa en mercados de M├®xico y LATAM.", "habilidades_tecnicas": ["Product lifecycle management y creaci├│n de roadmaps", "An├ílisis de datos y visualizaci├│n en Power BI", "An├ílisis de competencia y segmentaci├│n de clientes", "Desarrollo de nuevos productos (NPD)", "Metodolog├¡as tradicionales y agile-scrum", "Estrategias de precios y optimizaci├│n de m├írgenes", "Excel avanzado", "Jira para seguimiento de tareas", "SAP y Salesforce", "Conocimiento de regulaciones el├®ctricas y certificaciones", "Dise├▒o e ingenier├¡a de proyectos de iluminaci├│n", "Sistemas de energ├¡a solar PV", "Gesti├│n de forecast y SIOP"], "posiciones_recomendadas": ["Senior Product Manager - Sector Industrial/El├®ctrico", "Product Director - Manufacturing/Industrial Equipment", "Business Development Manager - LATAM", "Head of Product - Electrical/Energy Solutions", "Portfolio Manager - Industrial Products", "Innovation Manager - Electrical/Energy Sector", "Commercial Director - Technical Products LATAM", "Strategic Product Lead - B2B Industrial Solutions", "General Manager - Product Lines (Electrical/Energy)", "VP of Product Management - Manufacturing/Industrial"], "a├▒os_experiencia_total": 13}	2025-11-25 17:47:59.709382+00	3	1
3	cv	candidates/2025/11/Curriculum-MarioCruz-1.pdf	Curriculum+-+Mario+Cruz-1.pdf	CV cargado masivamente - Curriculum+-+Mario+Cruz-1.pdf	Mario Israel Cruz Gonz├ílez  \n \nTeléfono : 4434738028  \nEmail : mario.isr_03@hotmail.com  \nDirección : Benito Muñoz 320 Col . 18 de mayo 58258 , Morelia Mich  \n    \n \nObjetivo     Establecerme en una empresa donde pueda desarrollarme laboralmente colaborando \npara los fines de la misma.  \nAptitudes    Sentido de servicio, facilidad de aprendizaje, facilidad de palabra, actitud positiva, \nresolución  de problemas, trabajo bajo presión y manejo de personal  \n \nEducación  1985 -1991  \nEscuela Primaria ÔÇ£Emiliano ZapataÔÇØ   \nCol. Enrique Ramírez  \nDocumento Certificado  \n \n1991 -1994  \nEsc. Sec. Tec n.99 ÔÇ£Jose Rubén RomeroÔÇØ  \nDocumento Certificado  \n \n1994  -  1997  \nCONALEP  \nCarrera Técnica - Contabilidad  \nConstancia  \n \n1997  -  2000  \nUniversidad Michoacana de San Nicol├ís de Hidalgo  \nPsicología  \n                                                 \nConocimientos  \n  \nÔùÅ Windows  \nÔùÅ Microsoft Word  \nÔùÅ Hojas de C├ílculo: Excel,  \nÔùÅ Internet  \nÔùÅ Outlook  \nÔùÅ Power point  \n\nCapacitaciones  2004  ÔÇ£Cursos de Servicios de Seguridad PatrimonialÔÇØ   (10 hrs.)   Diploma  \n2006  ÔÇ£Cursos de protección empresarial y prevención de accidentesÔÇØ (10 hrs.)      \nDiploma  \n2008  Solución de Conflictos y Relaciones Humanas                           \n2008  Curso de Inteligencia Emocional  \n2008   Curso de Seguridad Industrial  \n2008  ÔÇ£Curso de primeros auxiliosÔÇØ impartido por La empresa Preseq  (8 hrs.)  \nDiploma  \n2008 ÔÇ£Cursos de evacuación e incendiosÔÇØ  impartidos por la empresa Preseq (8 \nhrs.) Diploma  \n2012  ÔÇ£ Curso de manejo de red de Hidrantes y  \nEvacuación de personalÔÇØ (10 hrs.)  \n2012  ÔÇ£ Curso de entrevistas para descubrir cuando una persona miente  \nDuración (3 días) Diploma  \n \nExperiencia \nprofesional                                               Inter -con S.A. de CV.  \nDe Enero 2004 al 2006  \n \nPuesto:  Jefe de servicio  \nPrincipales actividades:  \nÔÇó Responsable de la protección patrimonial zona Bajío  \nÔÇó Manejo de personal  \nCapacitación de oficiales de protección patrimonial en los siguientes puntos:  \n \nÔ£ö Actitud competitiva  \nÔ£ö Trato y atención al cliente  \nÔ£ö Imagen  \nÔ£ö Contratación de personal.  \n \nC.S.E. Corporativo, capacitación y servicios empresariales. S.C. México, D.F.                      \n(Coca Cola)  \n \nAntig├╝edad: de agosto del 2006 a la 2010  \n \nPuesto: Coordinador ÔÇ£BÔÇØ de Protección Patrimonial  \n├ürea de responsabilidad:  \nÔÇó Michoac├ín, Guanajuato Querétaro y parte de Toluca  \nPrincipales actividades:  \nÔ£ö Elaboración de estadísticas y seguimiento de accidentes, laborales, \nvehiculares personales, etcÔǪ  \nÔ£ö Capacitación de personal de seguridad en políticas de Protección \nPatrimonial en los siguientes temas:   \n \n \n \n \nÔùÅ Inducción de a agentes de seguridad  \nÔùÅ Control de accesos  \nÔùÅ B├ísicos de seguridad patrimonial  \nÔùÅ Manejo y resolución de crisis  \nÔùÅ Relaciones humanas  \nÔùÅ Trato y comunicación  \nÔùÅ Como usar tus cinco sentidos para beneficios de la venta  \n \nÔ£ö Platicas de Auto Protección, Cobro Seguro, Protección de Información \nmanejo y resolución de crisis, etc...  \n \nÔ£ö Investigaciones especiales (Robos, asaltos, accidentes etcÔǪ)  \n \n \n        \n                                                   Banco azteca  \n \nAntig├╝edad: de Septiembre del 2013 a la fecha  \n \nPuesto inicial: Ejecutivo de Servicio y Atención al Cliente (tiempo 5 meses)  \nExperiencia laboral:  \nÔ£ö Anfitrión  \nÔ£ö Supervisión de venta cruzada  \nÔ£ö Aclaraciones bancarias  \nÔ£ö Cierre de ventas   \n \nPuesto:  Vendedor especializado en prestamos personales (tiempo 8 Meses)  \nExperiencia laboral:  \nÔ£ö Venta de líneas de crédito  \nÔ£ö Captación  \nÔ£ö Seguros  \n \nPuesto: Subgerente de Servicios Financieros (tiempo 1 año)  \nExperiencia laboral:  \nÔ£ö Manejo de personal  \nÔ£ö Imagen de empleados y sucursal  \nÔ£ö Cierre de Venta y Ventas Cruzadas  \nÔ£ö Monitoreo y seguimiento de caja  \nÔ£ö Captación  \nÔ£ö Seguros  \n \nPuesto:  Gerente de Servicios Financieros  \nSucursal: 1546 Madero  \nÔ£ö Manejo de personal  \nÔ£ö Imagen de empleados y sucursal  \nÔ£ö Cierre de Venta y Ventas Cruzadas  \nÔ£ö Monitoreo y seguimiento de caja  \nÔ£ö Captación  \nÔ£ö Seguros  \nÔ£ö	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}], "educacion": [{"nivel": "Primaria", "carrera": "N/A", "institucion": "Escuela Primaria Emiliano Zapata", "anio_graduacion": "1991"}, {"nivel": "Secundaria", "carrera": "N/A", "institucion": "Esc. Sec. Tec n.99 Jose Rub├®n Romero", "anio_graduacion": "1994"}, {"nivel": "T├®cnico", "carrera": "Contabilidad", "institucion": "CONALEP", "anio_graduacion": "1997"}, {"nivel": "Licenciatura (incompleta)", "carrera": "Psicolog├¡a", "institucion": "Universidad Michoacana de San Nicol├ís de Hidalgo", "anio_graduacion": "2000"}], "fortalezas": ["Amplia experiencia en manejo y capacitaci├│n de personal", "Versatilidad profesional con experiencia en seguridad y sector financiero", "Progresi├│n de carrera demostrable con ascensos continuos", "S├│lidas habilidades en atenci├│n al cliente y ventas", "Experiencia en manejo de crisis y resoluci├│n de conflictos", "M├║ltiples certificaciones en ├íreas de seguridad y desarrollo personal", "Capacidad de trabajo bajo presi├│n", "Habilidades de liderazgo y supervisi├│n de equipos"], "areas_de_mejora": ["Completar estudios universitarios en Psicolog├¡a o ├írea relacionada", "Certificaciones espec├¡ficas del sector financiero (bancario)", "Incorporar conocimientos de idioma ingl├®s", "Actualizar habilidades tecnol├│gicas y herramientas digitales bancarias", "Certificaciones en gesti├│n de proyectos o administraci├│n", "Formaci├│n en marketing digital y estrategias de venta moderna"], "certificaciones": ["Servicios de Seguridad Patrimonial (2004)", "Protecci├│n empresarial y prevenci├│n de accidentes (2006)", "Soluci├│n de Conflictos y Relaciones Humanas (2008)", "Inteligencia Emocional (2008)", "Seguridad Industrial (2008)", "Primeros Auxilios (2008)", "Evacuaci├│n e incendios (2008)", "Manejo de red de Hidrantes y Evacuaci├│n de personal (2012)", "Entrevistas para descubrir cuando una persona miente (2012)"], "datos_personales": {"email": "mario.isr_03@hotmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4434738028", "nombre_completo": "Mario Israel Cruz Gonz├ílez"}, "experiencia_laboral": [{"logros": ["Capacitaci├│n de oficiales en actitud competitiva, trato al cliente e imagen", "Gesti├│n de contrataci├│n de personal", "Supervisi├│n de protecci├│n patrimonial en zona Baj├¡o"], "puesto": "Jefe de servicio", "empresa": "Inter-con S.A. de CV.", "periodo": "Enero 2004 - 2006", "descripcion": "Responsable de la protecci├│n patrimonial zona Baj├¡o con manejo de personal y capacitaci├│n de oficiales"}, {"logros": ["Elaboraci├│n de estad├¡sticas y seguimiento de accidentes laborales y vehiculares", "Capacitaci├│n de personal en pol├¡ticas de protecci├│n patrimonial", "Realizaci├│n de investigaciones especiales (robos, asaltos, accidentes)", "Implementaci├│n de pl├íticas de auto protecci├│n y manejo de crisis"], "puesto": "Coordinador B de Protecci├│n Patrimonial", "empresa": "C.S.E. Corporativo (Coca Cola)", "periodo": "Agosto 2006 - 2010", "descripcion": "Coordinaci├│n de protecci├│n patrimonial en Michoac├ín, Guanajuato, Quer├®taro y parte de Toluca"}, {"logros": ["Supervisi├│n de venta cruzada", "Gesti├│n de aclaraciones bancarias", "Cierre de ventas"], "puesto": "Ejecutivo de Servicio y Atenci├│n al Cliente", "empresa": "Banco Azteca", "periodo": "Septiembre 2013 - Febrero 2014 (5 meses)", "descripcion": "Atenci├│n al cliente, supervisi├│n de venta cruzada y aclaraciones bancarias"}, {"logros": ["Venta de l├¡neas de cr├®dito", "Captaci├│n de clientes", "Venta de seguros"], "puesto": "Vendedor especializado en pr├®stamos personales", "empresa": "Banco Azteca", "periodo": "Febrero 2014 - Octubre 2014 (8 meses)", "descripcion": "Especializaci├│n en venta de l├¡neas de cr├®dito, captaci├│n y seguros"}, {"logros": ["Gesti├│n y supervisi├│n de personal", "Control de imagen de empleados y sucursal", "Cierre de ventas y ventas cruzadas", "Monitoreo y seguimiento de operaciones de caja"], "puesto": "Subgerente de Servicios Financieros", "empresa": "Banco Azteca", "periodo": "Octubre 2014 - Octubre 2015 (1 a├▒o)", "descripcion": "Manejo de personal, imagen de sucursal y operaciones de venta"}, {"logros": ["Manejo completo de personal de sucursal", "Responsable de imagen corporativa", "Gesti├│n de ventas y ventas cruzadas", "Supervisi├│n de operaciones de caja", "Estrategias de captaci├│n y venta de seguros"], "puesto": "Gerente de Servicios Financieros", "empresa": "Banco Azteca", "periodo": "Octubre 2015 - Presente", "descripcion": "Gerencia integral de sucursal 1546 Madero con responsabilidad total de operaciones"}], "habilidades_blandas": ["Sentido de servicio", "Facilidad de aprendizaje", "Facilidad de palabra", "Actitud positiva", "Resoluci├│n de problemas", "Trabajo bajo presi├│n", "Manejo de personal", "Liderazgo", "Capacitaci├│n", "Atenci├│n al cliente", "Comunicaci├│n efectiva", "Manejo de crisis", "Relaciones humanas", "Inteligencia emocional"], "resumen_profesional": "Profesional con m├ís de 19 a├▒os de experiencia en seguridad patrimonial y servicios financieros. Trayectoria consolidada iniciando en protecci├│n patrimonial y coordinaci├│n de seguridad para empresas importantes como Coca Cola, evolucionando exitosamente hacia el sector financiero en Banco Azteca donde ha ascendido desde ejecutivo hasta gerente de servicios financieros. Amplia experiencia en manejo de personal, capacitaci├│n, atenci├│n al cliente y operaciones bancarias. Perfil orientado a resultados con s├│lidas habilidades de liderazgo y servicio al cliente.", "habilidades_tecnicas": ["Windows", "Microsoft Word", "Excel", "Internet", "Outlook", "PowerPoint", "Protecci├│n patrimonial", "Seguridad industrial", "Primeros auxilios", "Manejo de hidrantes", "Evacuaci├│n de personal", "Productos financieros", "Operaciones bancarias"], "posiciones_recomendadas": ["Gerente de Sucursal Bancaria", "Gerente Regional de Servicios Financieros", "Jefe de Operaciones Bancarias", "Coordinador de Seguridad Corporativa", "Gerente de Experiencia al Cliente", "Supervisor de Ventas Financieras", "Consultor en Protecci├│n Patrimonial", "Coordinador de Capacitaci├│n y Desarrollo", "Gerente de Riesgos y Seguridad", "Jefe de Atenci├│n al Cliente en Instituciones Financieras"], "a├▒os_experiencia_total": 19}	2025-11-25 17:48:58.677206+00	5	1
5	cv	candidates/2025/11/Curriculum-Sonia-Mtz---ok.pdf	Curriculum-Sonia-Mtz---ok.pdf	CV cargado masivamente - Curriculum-Sonia-Mtz---ok.pdf	SONIA  MARTINEZ  HERNANDEZ  \nHacienda  del Calvario  # 197.  Fraccionamiento  Real  de la Mina,  Morelia  Michoac├ín,  C.P.58332  \nsonic_mh@hotmail.com . Cel. 55 4378 -9139  \n \nGerente de Marketing con m├ís de 10 años de experiencia en la gestión y desarrollo de marcas \nreconocidas a nivel nacional e internacional. Experta en la creación de estrategias de marketing \nintegrales de comunicación interna y externa, así como desarrollo de campañas publicitarias y \ngestión de productos. Poseo una sólida trayectoria en la optimización de la experiencia del cliente, \nsiempre orientado a la consecución de resultados medibles y sostenibles.  \n \nCompetencias  \nEstrategia  de marca:  Capacidad  para  desarrollar  y ejecutar  estrategias  de marca  efectivas  alineadas \na los objetivos de la empresa con las necesidades del mercado.  \nDesarrollo  de Campañas  de comunicación  y publicitarias:  Experiencia  en la creación, \nimplementación y an├ílisis de campañas publicitarias y de comunicación.  \nActivaciones  BTL:  Habilidad  en la planificación  y ejecución  de activaciones  Below  the Line,  que \ngeneren un alto impacto y engagement con el p├║blico objetivo.  \nGestión de productos: Experiencia en el ciclo completo de vida del producto, categoría o marca,  \ndesde la concepción hasta el lanzamiento y la gestión post -venta.  \nInnovación  y Creatividad : Capacidad  para  pensar  de manera  innovadora  y creativa  para  desarrollar \ncampañas y soluciones de marketing que destaquen en el mercado.  \nGestión de Presupuestos: Experiencia en la gestión y optimización de presupuestos de marketing \npara maximizar el retorno de inversión.  \nLiderazgo  y Gestión  de Equipos:  Habilidades  para  liderar  y motivar  equipos  multidisciplinarios, \nfomentando un ambiente de trabajo colaborativo y orientado a resultados.  \nComunicación  y Negociación:  Fuertes  habilidades  de comunicación y  negociación  para  gestionar \nrelaciones con proveedores, agencias y otros stakeholders clave.  \n \nFormación  Académica  \nLicenciada  en Mercadotecnia  titulada  y con cédula  profesional  por la U de G Universidad  de \nGuadalajara. CUCEA Centro Universitario  de Ciencias  Económico  Administrativas.  \nIdiomas:  Inglés  avanzado  PROULEX  Programa  Universitario  de Lenguas  Extranjeras  de la U de G. \nProgramas:  ORACLE  / MS Office/SAP.  \n\nEmpleo  Actual  Morelia  Michoac├ín  \nSeptiembre  2024 - A la fecha . C a p i l l a s S e ñ o r i a l e s . Gerente  Jr de  Marketing  \nActividades:  \nÔÇó Desarrollo  del plan  de marketing  para  las marcas  corporativas  \nÔÇó Desarrollo  de estrategias  de comunicación  interna  para  colaboradores  y vendedores  \nÔÇó Lanzamientos  de nuevos  productos  y servicios  \nÔÇó Definición  de portafolio  de productos  \nÔÇó Gestión de presupuesto  \nDesarrollo  \nJunio  2022 -Septiembre  2024 . C a p i l l a s S e ñ o r i a l e s . Coordinadora  de Marketing para  Morelia  \ny Tapachula  \nActividades:  \nÔÇó Desarrollo  y ejecución  de las actividades  de marketing  de las sede s Morelia y Tapachula, \npremiaciones , viajes  para  la fuerza  de ventas , eventos  para  clientes  externos . \nÔÇó Negociación  de espacios  para  prospección  y trato con proveedores  \nÔÇó Construcción  de relaciones  sólidas  con instituciones  gubernamentales,  culturales,  medios  de \ncomunicación, organizaciones, asociaciones etc.  \nÔÇó Gestión  de presupuesto  \nÔÇó Auditorías  de imagen  y an├ílisis  de competencia  \n \nFebrero  2022 . Universidad  Montrer.  Profesor  de Licenciaturas  SDM  \nMaterias:  \nInvestigación de mercados I \nInvestigación  de mercados  II \nMercadotecnia  Digital  \n \nMarzo  2020  INESCI.  Instituto  de Cosmetología  y Cosmiatría.  Profesor  a nivel  Licenciatura   \nMaterias:  \nMarketing  de productos  y servicios. \nAdministración B├ísica.  \nPlan  de negocios.  \n \nExperiencia  Laboral  Anterior  Ciudad  de México  \nTrabajé 11 años en la empresa colombiana Carvajal Educación fabricante de los productos \nescolares  (cuadernos, colores, mochilas  etc.) de  las marcas  Norma,  Jean  Book,  Kiut entre  otras.  \n \nDirigiendo  y participando  con éxito  en diferentes  equipos  de trabajo  y proyectos  del ├írea  de \nMarketing.  \n \nLogrando  así contribuir  sustancialmente al  crecimiento en el reconocimiento y la participación del \nmercado de las diferentes marcas a nivel nacional.  \nEnero  2017 - Abril  2019  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  DE TRADE  MARKETING . \n \nGESTION  DE TRADE  PARA  CANALES  MODERNO  Y TRADICONAL.  Objetivo  Incrementar  las ventas  a través \nde estrategias de Merchandising y Category Management, en diferentes canales comerciales y puntos \nde venta. Logrando ser Stationary Category Manager de Soriana.  \nDesarrollo del punto de venta con material POP y negociaciones para su colocación en diferentes \ncadenas  comerciales  con el objetivo  de incrementar  los indicadores  de Sell in y Sell Out,  contribuyendo \nal posicionamiento y top of mind de la marca.  \nAdministración y gestión de un presupuesto anual superior a los 20 millones de pesos optimizando \nrecursos  para  maximizar  el retorno  de inversión  y alcanzar  los objetivos  estratégicos  de cada  marca  del \nportafolio. Reporte directo  2 analistas de TMKT, 1 analista de categoría, 1 asistente  \n \nEnero  2015 -Enero  2017:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  DE MARCAS  JUVENILES  \n \nGESTION INTEGRAL DE LAS MARCAS JUVENILES. Objetivo Asegurar el desarrollo y crecimiento de \nmarcas como Jean Book, Kiut, Ferrari principalmente, adem├ís del resto de marcas juveniles del \nportafolio. Desarrollo de producto, Negociaciones con licencias, seguimiento a mínimos \ngarantizados, Royalty Reports, Investigación de mercados, Promociones,  Campañas publicitarias. \nReporte directo 1 asistente  \n \nEnero  2012 -Enero  2015:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  DE CATEGOR├ìA . \nGESTION  INTEGRAL  DE LAS CATEGOR├ìAS  DE IMPORTADOS.  MOCHILAS,  LONCHERAS,  ESTUCHES,  \nSUPERCARPETAS Y AGENDAS. Objetivo: Desarrollo e introducción de las categorías en México. \nNegociación  conproveedores  en China  y Brasil,  consolidación  del forecast.  seguimiento  al proceso  de \nimportación y colocación por cadena.  \n \nEnero  2010 -Enero  2012:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. GERENTE  JR. DE PRODUCTO . \nDESARROLLO  Y GESTI├ôN  DE UNA NUEVA  L├ìNEA  DE PRODUCTOS  UNIVERSITARIOS.  Objetivo:  \nConformar el portafolio de la Línea Universitaria Norma, y desarrollar el posicionamiento de los \nnuevos productos, a través  de actividades BTL  como el ÔÇ£tour universitarioÔÇØ, coordinación del plan  de \nmedios, promociones, lanzamientos y capacitaciones a la fuerza de ventas, diseño de cat├ílogos de \nproductos, seg├║n temporada.  \n \nEnero  2008 -Enero  2010:  CARVAJAL  EDUCACI├ôN  S.A. DE C.V. ASISTENTE  DE MERCADEO  \nObjetivo: Facilitar y agilizar la toma de decisiones de las 2 gerencias de producto existentes. \nSeguimiento y control de diferentes procesos. Generación y seguimiento a órdenes de compra. \nArchivo y reporte de gastos. Trabajo con agencias de diseño e investigación de mercados.  \nOtras  empresas  donde  he laborado  \nÔÇó EBC Escuela  Bancaria  y comercial  (Universidad)  2014 -2015  Profesor  a \nnivel licenciatura del Colegio de Mercadotecnia.  \nÔÇó Scholastic  de México  (Editorial).  2007 -2008  Editora  del club  de lectura  \nÔÇó Grupo  Prom  y Promarket  (Agencias  de promociones)  2005 -2007  Ejecutivo \ndecuenta  \nÔÇó FIL Guadalajara . Invitado  Cataluña.  2004  Asistente  de Prensa  y Difusión	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Avanzado", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Mercadotecnia", "institucion": "Universidad de Guadalajara - CUCEA", "anio_graduacion": "No especificado"}, {"nivel": "Ingl├®s avanzado", "carrera": "Idiomas", "institucion": "PROULEX - Programa Universitario de Lenguas Extranjeras U de G", "anio_graduacion": "No especificado"}], "fortalezas": ["Amplia experiencia en gesti├│n de marcas nacionales e internacionales (Norma, Jean Book, Kiut, Ferrari)", "Trayectoria comprobada de 11 a├▒os en una sola empresa con ascenso progresivo", "Expertise en trade marketing y category management con logros destacados (Category Manager de Soriana)", "Capacidad de gesti├│n de presupuestos millonarios (20+ millones de pesos) con optimizaci├│n de ROI", "Experiencia internacional en negociaciones con proveedores en China y Brasil", "Habilidades de liderazgo y gesti├│n de equipos multidisciplinarios", "Perfil vers├ítil: combina experiencia corporativa con docencia universitaria", "Dominio de herramientas tecnol├│gicas (ORACLE, SAP, MS Office)", "Ingl├®s avanzado certificado", "Experiencia completa en ciclo de vida de productos desde concepci├│n hasta post-venta", "Capacidad de construir relaciones institucionales s├│lidas con stakeholders diversos", "Experiencia en m├║ltiples canales: moderno, tradicional y digital"], "areas_de_mejora": ["El CV no especifica a├▒os de graduaci├│n ni fechas exactas de certificaciones acad├®micas", "Podr├¡a beneficiarse de certificaciones adicionales en marketing digital o data analytics", "Experiencia en Capillas Se├▒oriales es relativamente reciente (2 a├▒os), podr├¡a profundizar m├ís en logros cuantificables", "Falta especificar certificaciones en herramientas digitales modernas (Google Analytics, Meta Ads, CRM, etc.)", "No se mencionan conocimientos en metodolog├¡as ├ígiles o transformaci├│n digital", "Podr├¡a ampliar experiencia en e-commerce y marketing digital avanzado", "Ser├¡a valioso incluir m├®tricas espec├¡ficas de resultados obtenidos (% de crecimiento, ROI, market share)", "Falta menci├│n de experiencia en redes sociales y marketing de influencers", "Podr├¡a fortalecer conocimientos en automatizaci├│n de marketing y herramientas de CRM actuales"], "certificaciones": ["C├®dula profesional en Mercadotecnia", "PROULEX - Programa Universitario de Lenguas Extranjeras"], "datos_personales": {"email": "sonic_mh@hotmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "55 4378-9139", "nombre_completo": "Sonia Martinez Hernandez"}, "experiencia_laboral": [{"logros": ["Desarrollo del plan de marketing para las marcas corporativas", "Desarrollo de estrategias de comunicaci├│n interna para colaboradores y vendedores", "Lanzamientos de nuevos productos y servicios", "Definici├│n de portafolio de productos", "Gesti├│n de presupuesto"], "puesto": "Gerente Jr de Marketing", "empresa": "Capillas Se├▒oriales", "periodo": "Septiembre 2024 - Actualidad", "descripcion": "Gesti├│n integral de marketing corporativo para las marcas de la empresa"}, {"logros": ["Desarrollo y ejecuci├│n de actividades de marketing en sedes Morelia y Tapachula", "Organizaci├│n de premiaciones, viajes para fuerza de ventas y eventos para clientes externos", "Negociaci├│n de espacios para prospecci├│n y trato con proveedores", "Construcci├│n de relaciones s├│lidas con instituciones gubernamentales, culturales y medios", "Gesti├│n de presupuesto y auditor├¡as de imagen", "An├ílisis de competencia"], "puesto": "Coordinadora de Marketing para Morelia y Tapachula", "empresa": "Capillas Se├▒oriales", "periodo": "Junio 2022 - Septiembre 2024", "descripcion": "Coordinaci├│n de actividades de marketing en dos sedes, gesti├│n de eventos y relaciones institucionales"}, {"logros": ["Impartici├│n de Investigaci├│n de mercados I y II", "Docencia en Mercadotecnia Digital"], "puesto": "Profesor de Licenciaturas SDM", "empresa": "Universidad Montrer", "periodo": "Febrero 2022", "descripcion": "Docencia a nivel licenciatura en materias de investigaci├│n de mercados y marketing digital"}, {"logros": ["Impartici├│n de Marketing de productos y servicios", "Ense├▒anza de Administraci├│n B├ísica", "Docencia en Plan de negocios"], "puesto": "Profesor a nivel Licenciatura", "empresa": "INESCI - Instituto de Cosmetolog├¡a y Cosmiatr├¡a", "periodo": "Marzo 2020", "descripcion": "Docencia en materias de marketing y administraci├│n"}, {"logros": ["Incremento de ventas a trav├®s de estrategias de Merchandising y Category Management", "Logr├│ ser Stationary Category Manager de Soriana", "Desarrollo del punto de venta con material POP en diferentes cadenas comerciales", "Incremento de indicadores de Sell in y Sell Out", "Administraci├│n y gesti├│n de presupuesto anual superior a 20 millones de pesos", "Optimizaci├│n de recursos para maximizar el retorno de inversi├│n", "Liderazgo de equipo: 2 analistas de TMKT, 1 analista de categor├¡a, 1 asistente"], "puesto": "Gerente de Trade Marketing", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2017 - Abril 2019", "descripcion": "Gesti├│n de trade marketing para canales moderno y tradicional, incremento de ventas mediante estrategias de merchandising"}, {"logros": ["Asegur├│ el desarrollo y crecimiento de marcas juveniles", "Desarrollo de producto y negociaciones con licencias", "Seguimiento a m├¡nimos garantizados y Royalty Reports", "Investigaci├│n de mercados, promociones y campa├▒as publicitarias", "Liderazgo de 1 asistente"], "puesto": "Gerente de Marcas Juveniles", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2015 - Enero 2017", "descripcion": "Gesti├│n integral de marcas juveniles del portafolio (Jean Book, Kiut, Ferrari)"}, {"logros": ["Desarrollo e introducci├│n de categor├¡as en M├®xico", "Negociaci├│n con proveedores en China y Brasil", "Consolidaci├│n del forecast", "Seguimiento al proceso de importaci├│n y colocaci├│n por cadena"], "puesto": "Gerente de Categor├¡a", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2012 - Enero 2015", "descripcion": "Gesti├│n integral de categor├¡as de productos importados (mochilas, loncheras, estuches, supercarpetas y agendas)"}, {"logros": ["Conformaci├│n del portafolio de la L├¡nea Universitaria Norma", "Desarrollo del posicionamiento de nuevos productos", "Actividades BTL como el 'tour universitario'", "Coordinaci├│n del plan de medios, promociones y lanzamientos", "Capacitaciones a la fuerza de ventas", "Dise├▒o de cat├ílogos de productos seg├║n temporada"], "puesto": "Gerente Jr. de Producto", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2010 - Enero 2012", "descripcion": "Desarrollo y gesti├│n de l├¡nea de productos universitarios"}, {"logros": ["Facilit├│ la toma de decisiones de 2 gerencias de producto", "Seguimiento y control de diferentes procesos", "Generaci├│n y seguimiento a ├│rdenes de compra", "Trabajo con agencias de dise├▒o e investigaci├│n de mercados"], "puesto": "Asistente de Mercadeo", "empresa": "Carvajal Educaci├│n S.A. de C.V.", "periodo": "Enero 2008 - Enero 2010", "descripcion": "Soporte a gerencias de producto en diversos procesos administrativos y operativos"}, {"logros": [], "puesto": "Profesor a nivel licenciatura", "empresa": "EBC Escuela Bancaria y Comercial", "periodo": "2014 - 2015", "descripcion": "Docencia en el Colegio de Mercadotecnia"}, {"logros": [], "puesto": "Editora del club de lectura", "empresa": "Scholastic de M├®xico", "periodo": "2007 - 2008", "descripcion": "Editorial especializada en contenido educativo"}, {"logros": [], "puesto": "Ejecutivo de cuenta", "empresa": "Grupo Prom y Promarket", "periodo": "2005 - 2007", "descripcion": "Agencias de promociones"}, {"logros": [], "puesto": "Asistente de Prensa y Difusi├│n", "empresa": "FIL Guadalajara - Invitado Catalu├▒a", "periodo": "2004", "descripcion": "Apoyo en actividades de prensa y difusi├│n en la Feria Internacional del Libro"}], "habilidades_blandas": ["Liderazgo", "Gesti├│n de equipos multidisciplinarios", "Comunicaci├│n efectiva", "Negociaci├│n", "Innovaci├│n", "Creatividad", "Orientaci├│n a resultados", "Trabajo colaborativo", "Construcci├│n de relaciones institucionales", "Capacidad anal├¡tica", "Toma de decisiones"], "resumen_profesional": "Gerente de Marketing con m├ís de 20 a├▒os de experiencia profesional, destacando 10+ a├▒os en gesti├│n y desarrollo de marcas reconocidas a nivel nacional e internacional. Trayectoria consolidada en Carvajal Educaci├│n (11 a├▒os) donde ascendi├│ desde Asistente de Mercadeo hasta Gerente de Trade Marketing, gestionando presupuestos superiores a 20 millones de pesos. Experta en estrategias de marketing integral, comunicaci├│n, desarrollo de campa├▒as publicitarias, trade marketing, category management y gesti├│n de productos. Actualmente desempe├▒├índose como Gerente Jr de Marketing en Capillas Se├▒oriales. Combina experiencia corporativa con docencia universitaria en instituciones como Universidad Montrer, INESCI y EBC. Perfil vers├ítil con s├│lidas habilidades en liderazgo de equipos, negociaci├│n y optimizaci├│n de presupuestos, siempre orientada a resultados medibles y sostenibles.", "habilidades_tecnicas": ["Estrategia de marca", "Desarrollo de campa├▒as publicitarias", "Activaciones BTL", "Gesti├│n de productos", "Category Management", "Merchandising", "Trade Marketing", "Investigaci├│n de mercados", "Gesti├│n de presupuestos", "ORACLE", "MS Office", "SAP", "An├ílisis de competencia", "Plan de medios", "Material POP", "Forecast", "Procesos de importaci├│n", "Negociaci├│n con licencias", "Royalty Reports"], "posiciones_recomendadas": ["Gerente de Marketing Senior", "Director de Marketing", "Gerente de Trade Marketing", "Gerente de Marca (Brand Manager)", "Gerente de Category Management", "Director de Comunicaci├│n y Marketing", "Gerente de Marketing Estrat├®gico", "Gerente Regional de Marketing", "Consultor Senior de Marketing", "Gerente de Desarrollo de Productos", "Director de Experiencia del Cliente", "Coordinador Nacional de Marketing", "Gerente de Marketing BTL y Activaciones", "Head of Marketing", "Profesor Universitario de Marketing (tiempo parcial)", "Gerente de Portafolio de Marcas"], "a├▒os_experiencia_total": 20}	2025-11-25 17:54:14.938721+00	7	7
6	cv	candidates/2025/11/Leonardo_Albert_Cv_1.pdf	Leonardo Albert Cv (1).pdf	CV cargado masivamente - Leonardo Albert Cv (1).pdf	LEONARDO ALBERT HERN├üNDEZ MELCHOR\nEstudiante de Desarrollo de Software Multiplataforma | Técnico en Electromec├ínica Industrial\n720 429 2027 leonardohm1904@gmail.com www.linkedin.com/in/leo-hm-2a222b250 Toluca, México\nPERFIL PROFESIONAL\nEstudiante de Desarrollo de Software Multiplataforma con una base en electromec├ínica industrial, buscando aplicar mis habilidades técnicas y \ncreativas en el desarrollo de soluciones web innovadoras. Experiencia en el desarrollo de aplicaciones web utilizando PHP, Laravel, React y \nJavaScript, así como en el manejo de bases de datos SQL y NoSQL. Apasionado por el aprendizaje continuo y la resolución de problemas, con un \nenfoque en la creación de aplicaciones eficientes y de alta calidad.\nPROYECTOS\nSistema de Gestión de Pacientes Clínicos (PHP) Lerma, México\nDesarrollador web 05/2024 - 08/2024\nDesarrollé una aplicación web completa para la gestión de pacientes en clínicas, utilizando PHP.\nImplementé funcionalidades para el registro de pacientes, historial médico, citas y gestión de expedientes.\nCreación de una interfaz de usuario intuitiva para facilitar la interacción con el sistema.\nInvernadero IoT y Sistema de Control de Pacientes (React y Laravel) Lerma, México\nDesarrollador Full-Stack 09/2024 - 12/2024\nDesarrollé un sistema IoT para la monitorización y control de un invernadero, utilizando sensores y actuadores.\nCreé una aplicación web con React para la visualización de datos del invernadero y el control remoto de dispositivos.\nRediseñé y mejoré el sistema de control de pacientes, utilizando el framework Laravel para una arquitectura m├ís robusta y escalable.\nSistema IoT de Control de Inventarios (Vite + React). Lerma, México\nDesarrollador Full-Stack 01/2025 - 04/2025\nDesarrollé un sistema IoT para el control de inventarios, que incluye la conexión de dispositivos IoT a una aplicación web.\nUtilicé Vite y React para crear una interfaz de usuario moderna y din├ímica para la gestión de inventarios.\nImplementé funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generación de informes.\nFORTALEZAS\nTrabajo en equipo\nColaboración efectiva con otros \nestudiantes en proyectos de desarrollo, \naportando ideas y conocimientos para \nlograr objetivos comunes.Aprendizaje continuo\nPasión por aprender nuevas tecnologías \ny metodologías de desarrollo, \nmanteniéndome actualizado con las \n├║ltimas tendencias en la industria.Resolución de Problemas\nCapacidad para analizar y resolver \nproblemas complejos de software y \nhardware, encontrando soluciones \neficientes y creativas.\nEDUCACI├ôN\nCONALEP Plantel Toluca Toluca, México\nElectromec├ínica Industrial 2019 - 2022\nUniversidad Tecnológica del Valle de Toluca Lerma, México\nTSU en Tecnologías de la Información ├ürea Desarrollo de Software Multiplataforma 2023 - Presente\nIDIOMAS\nEspañolNativo InglésBase\nHABILIDADES\nDesarrollo WebGestión de Bases de DatosControl de VersionesComunicación TécnicaDocumentaciónCoordinación de equipo\nNormas y est├índares de diseñoResolución de ProblemasAprendizaje ContinuoTrabajo en Equipo\nwww.enhancv.com¯ü¡Desarr ollado porÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\n¯Çò ¯ÇÑ G	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "T├®cnico", "carrera": "Electromec├ínica Industrial", "institucion": "CONALEP Plantel Toluca", "anio_graduacion": "2022"}, {"nivel": "TSU", "carrera": "Tecnolog├¡as de la Informaci├│n - ├ürea Desarrollo de Software Multiplataforma", "institucion": "Universidad Tecnol├│gica del Valle de Toluca", "anio_graduacion": "En curso (2023 - Presente)"}], "fortalezas": ["Versatilidad t├®cnica: Combina conocimientos de electromec├ínica con desarrollo de software, ideal para proyectos IoT", "Stack tecnol├│gico moderno: Dominio de tecnolog├¡as actuales como React, Laravel, Vite y PHP", "Experiencia Full-Stack: Capacidad demostrada para trabajar tanto en frontend como backend", "Enfoque pr├íctico: Portfolio con tres proyectos completos que muestran aplicaci├│n real de conocimientos", "Actitud proactiva: Fuerte compromiso con el aprendizaje continuo y actualizaci├│n tecnol├│gica", "Habilidades colaborativas: Experiencia trabajando en equipo y coordinando proyectos", "Creatividad en soluciones: Capacidad para desarrollar aplicaciones innovadoras integrando IoT con aplicaciones web"], "areas_de_mejora": ["Nivel de ingl├®s: Mejorar el dominio del idioma para acceder a m├ís recursos t├®cnicos y oportunidades internacionales", "Experiencia profesional: Buscar oportunidades de pr├ícticas o trabajo en empresas para complementar experiencia acad├®mica", "Certificaciones: Obtener certificaciones oficiales en tecnolog├¡as clave (AWS, Azure, React, Laravel) para validar conocimientos", "Metodolog├¡as ├ígiles: Ampliar conocimientos en SCRUM, Kanban y otras metodolog├¡as de desarrollo", "Testing: Profundizar en pruebas unitarias, integraci├│n y automatizaci├│n de testing", "DevOps: Desarrollar habilidades en CI/CD, Docker, contenedores y deployment", "Proyectos con mayor escala: Trabajar en aplicaciones con mayor volumen de usuarios y complejidad arquitect├│nica", "Networking profesional: Participar en comunidades de desarrolladores, meetups y eventos de tecnolog├¡a"], "certificaciones": [], "datos_personales": {"email": "leonardohm1904@gmail.com", "ciudad": "Toluca", "estado": "M├®xico", "telefono": "720 429 2027", "nombre_completo": "Leonardo Albert Hern├índez Melchor"}, "experiencia_laboral": [{"logros": ["Desarroll├│ una aplicaci├│n web completa para la gesti├│n de pacientes en cl├¡nicas utilizando PHP", "Implement├│ funcionalidades para el registro de pacientes, historial m├®dico, citas y gesti├│n de expedientes", "Cre├│ una interfaz de usuario intuitiva para facilitar la interacci├│n con el sistema"], "puesto": "Desarrollador Web", "empresa": "Proyecto Acad├®mico", "periodo": "05/2024 - 08/2024", "descripcion": "Sistema de Gesti├│n de Pacientes Cl├¡nicos desarrollado en PHP"}, {"logros": ["Desarroll├│ un sistema IoT para la monitorizaci├│n y control de un invernadero utilizando sensores y actuadores", "Cre├│ una aplicaci├│n web con React para la visualizaci├│n de datos del invernadero y el control remoto de dispositivos", "Redise├▒├│ y mejor├│ el sistema de control de pacientes utilizando Laravel para una arquitectura m├ís robusta y escalable"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "09/2024 - 12/2024", "descripcion": "Invernadero IoT y Sistema de Control de Pacientes utilizando React y Laravel"}, {"logros": ["Desarroll├│ un sistema IoT para el control de inventarios con conexi├│n de dispositivos IoT a una aplicaci├│n web", "Utiliz├│ Vite y React para crear una interfaz de usuario moderna y din├ímica para la gesti├│n de inventarios", "Implement├│ funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generaci├│n de informes"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "01/2025 - 04/2025", "descripcion": "Sistema IoT de Control de Inventarios desarrollado con Vite + React"}], "habilidades_blandas": ["Trabajo en equipo", "Aprendizaje continuo", "Resoluci├│n de problemas", "Comunicaci├│n t├®cnica", "Coordinaci├│n de equipo", "Colaboraci├│n efectiva", "Pensamiento creativo"], "resumen_profesional": "Estudiante avanzado de Desarrollo de Software Multiplataforma con formaci├│n t├®cnica en Electromec├ínica Industrial. Perfil junior con aproximadamente 1 a├▒o de experiencia pr├íctica en desarrollo de aplicaciones web y sistemas IoT a trav├®s de proyectos acad├®micos. Demuestra competencia en tecnolog├¡as modernas como PHP, Laravel, React y JavaScript, con capacidad para desarrollar soluciones full-stack. Posee una combinaci├│n ├║nica de habilidades t├®cnicas en software y conocimientos de hardware, lo que le permite abordar proyectos IoT de manera integral. Destaca por su enfoque en el aprendizaje continuo y su capacidad para resolver problemas complejos de forma creativa.", "habilidades_tecnicas": ["PHP", "Laravel", "React", "JavaScript", "Vite", "Bases de datos SQL", "Bases de datos NoSQL", "Desarrollo Web", "IoT (Internet of Things)", "Control de Versiones", "Gesti├│n de Bases de Datos", "Normas y est├índares de dise├▒o", "Documentaci├│n"], "posiciones_recomendadas": ["Desarrollador Junior Full-Stack", "Desarrollador Web Junior (PHP/Laravel)", "Desarrollador Frontend Junior (React)", "Desarrollador de Aplicaciones IoT Junior", "Practicante de Desarrollo de Software", "Desarrollador Backend Junior (PHP/Laravel)", "Ingeniero de Software Junior", "Desarrollador de Sistemas Web", "T├®cnico Desarrollador de Aplicaciones Web", "Asistente de Desarrollo de Software"], "a├▒os_experiencia_total": 1}	2025-11-25 17:54:40.785765+00	8	7
2	cv	candidates/2025/11/Curriculo_1.pdf	Curriculo (1).pdf	CV cargado masivamente - Curriculo (1).pdf	CurrículoGuillermo Miguel García ManzoCiudad: ZamoraEstado: Michoac├ínPaís: MéxicoC.P.: 59650Correo electrónico: ggarciama76@gmail.comCelular: 3312945542Experiencia 18 años en Microfinanzas, crédito y cobranzaObjetivo profesionalMi ├írea de especialidadAdministraciónCrédito y cobranzaPlaneación estratégicaExperiencia ProfesionalPresicoGiro: FinancieroPuesto: Gerente regional comercialFecha de entrada: March 2024Fecha de salida: Trabajo actualApertura de la región de Jalisco en 2024, la meta es lograr aperturar 60 coordinaciones de microcréditos; y mantener la cartera en 90%Acceso Financiero mxGiro: SOFOM microcréditosPuesto: Director de operacionesFecha de entrada: January 2023Fecha de salida: December 2023Apertura de 15 rutas de Microcréditos a mujeres en 5 estados (Jalisco, Michoac├ín, Querétaro, Guanajuato y Aguascalientes), con un crecimiento de 14,500 clientes en 11 meses, y un apertura de 5 sucursales de microcréditos a negocios en las mismas sedes; a cargo de 140 colaboradoresFinvivir Sofom ENRGiro: Microcréditos\nPuesto: Director de RecuperaciónFecha de entrada: January 2011Fecha de salida: January 2023Liderar y elaborar la estrategia nacional del departamento de Recuperación de la compañía; trabajando con 5 marcas de Microcréditos actualmente;  seguimientos y control,  de los índices por regiones; desarrollo y formación de los ejecutivos de Recuperación; recuperación de cartera extrajudicial y judicial, seguimiento y gestión de los juicios mercantilesCoincidir Servicios FinancierosGiro:Puesto: Gerente Regional comercialFecha de entrada: April 2009Fecha de salida: January 2011Seguimiento y control de la colocación de créditos ( prospección, venta y an├ílisis) de varias sucursales de la region Michoacan, así como la Recuperación de la cartera generada o en mora; teniendo a cargo 7 sucursalesCréditos Pronegocio Grupo BanorteGiro:Puesto: Gerente de sucursalFecha de entrada: January 2006Fecha de salida: April 2009Líder de sucursal, Zamora; cambaceo, prospección de Créditos para actividades productivas de $3,000 a 30,000; Recuperación de cartera en Mora siendo por año y medio la sucursal 3 del país con los mejores índices de MoraEducaciónUniversitario - Titulado (1995 - 1999)Universidad del Valle de AtemajacMaestría (2001 - 2003)Universidad del Valle de AtemajacMaestría (2014 - 2016)Universidad PanamericanaDiplomado (2017 - 2017)ICAMIIdiomasInglés Intermedio\nHabilidadesDesarrollo de equipos, Negociación y LiderazgoGerencia regional financiero/retailB├ísicoB├ísicoMec├ínica automotrizAdministraciónCarteras de 400 millones de pesosExp en trasporteEdi (electronic data interchange)Experiencia como gerente de crédito y cobranzaseguimiento y controlsegurosdirector comercialoperaciones de créditooperaciones y ventasMi salario aproximado: $48,500.00Dispuesto a reubicarte: Sí	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Intermedio", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "No especificada", "institucion": "Universidad del Valle de Atemajac", "anio_graduacion": "1999"}, {"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad del Valle de Atemajac", "anio_graduacion": "2003"}, {"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad Panamericana", "anio_graduacion": "2016"}, {"nivel": "Diplomado", "carrera": "No especificada", "institucion": "ICAMI", "anio_graduacion": "2017"}], "fortalezas": ["Amplia experiencia (18 a├▒os) en el sector de microfinanzas", "Capacidad demostrada para expansi├│n territorial y apertura de nuevas operaciones", "Experiencia en gesti├│n de equipos grandes (hasta 140 colaboradores)", "Experticia en recuperaci├│n de cartera y reducci├│n de ├¡ndices de mora", "Formaci├│n acad├®mica s├│lida con dos maestr├¡as", "Resultados cuantificables: crecimiento de 14,500 clientes en 11 meses", "Conocimiento profundo del sector de microcr├®ditos a mujeres y negocios", "Experiencia multinivel: desde gerencia de sucursal hasta direcci├│n nacional", "Gesti├│n de carteras de alto volumen (400 millones de pesos)"], "areas_de_mejora": ["Fortalecer nivel de ingl├®s de intermedio a avanzado para mayor competitividad", "Incluir certificaciones espec├¡ficas del sector financiero (riesgo crediticio, finanzas corporativas)", "Detallar los programas espec├¡ficos de las maestr├¡as cursadas", "Agregar m├®tricas espec├¡ficas de ROI y eficiencia operativa", "Incorporar conocimientos en transformaci├│n digital y fintech", "Desarrollar habilidades en an├ílisis de datos avanzado y herramientas anal├¡ticas", "Especificar experiencia con regulaciones financieras (CNBV, Condusef)"], "certificaciones": ["Diplomado ICAMI (2017)"], "datos_personales": {"email": "ggarciama76@gmail.com", "ciudad": "Zamora", "estado": "Michoac├ín", "telefono": "3312945542", "nombre_completo": "Guillermo Miguel Garc├¡a Manzo"}, "experiencia_laboral": [{"logros": ["Meta de apertura de 60 coordinaciones de microcr├®ditos", "Mantener la cartera en 90%"], "puesto": "Gerente Regional Comercial", "empresa": "Presico", "periodo": "Marzo 2024 - Actualidad", "descripcion": "Apertura de la regi├│n de Jalisco en 2024"}, {"logros": ["Apertura de 15 rutas de microcr├®ditos a mujeres en 5 estados (Jalisco, Michoac├ín, Quer├®taro, Guanajuato y Aguascalientes)", "Crecimiento de 14,500 clientes en 11 meses", "Apertura de 5 sucursales de microcr├®ditos a negocios", "Gesti├│n de 140 colaboradores"], "puesto": "Director de Operaciones", "empresa": "Acceso Financiero MX", "periodo": "Enero 2023 - Diciembre 2023", "descripcion": "Direcci├│n de operaciones de microcr├®ditos multi-estado"}, {"logros": ["Trabajo con 5 marcas de microcr├®ditos", "Control de ├¡ndices por regiones", "Desarrollo y formaci├│n de ejecutivos de Recuperaci├│n", "Recuperaci├│n de cartera extrajudicial y judicial", "Seguimiento y gesti├│n de juicios mercantiles"], "puesto": "Director de Recuperaci├│n", "empresa": "Finvivir Sofom ENR", "periodo": "Enero 2011 - Enero 2023", "descripcion": "Liderazgo de la estrategia nacional del departamento de Recuperaci├│n"}, {"logros": ["Gesti├│n de 7 sucursales", "Prospecci├│n, venta y an├ílisis de cr├®ditos", "Recuperaci├│n de cartera generada o en mora"], "puesto": "Gerente Regional Comercial", "empresa": "Coincidir Servicios Financieros", "periodo": "Abril 2009 - Enero 2011", "descripcion": "Seguimiento y control de colocaci├│n de cr├®ditos en regi├│n Michoac├ín"}, {"logros": ["Colocaci├│n de cr├®ditos de $3,000 a $30,000 para actividades productivas", "Sucursal n├║mero 3 del pa├¡s con mejores ├¡ndices de mora durante a├▒o y medio"], "puesto": "Gerente de Sucursal", "empresa": "Cr├®ditos Pronegocio Grupo Banorte", "periodo": "Enero 2006 - Abril 2009", "descripcion": "Liderazgo de sucursal Zamora, especializado en cr├®ditos productivos"}], "habilidades_blandas": ["Liderazgo", "Negociaci├│n", "Desarrollo de equipos", "Gesti├│n de personal"], "resumen_profesional": "Ejecutivo senior con 18 a├▒os de experiencia especializada en microfinanzas, cr├®dito y cobranza. Trayectoria s├│lida en instituciones financieras liderando operaciones regionales y nacionales, con enfoque en microcr├®ditos. Experto en recuperaci├│n de cartera, expansi├│n comercial y gesti├│n de equipos numerosos. Ha demostrado capacidad para aperturar nuevas regiones, gestionar carteras superiores a 400 millones de pesos y liderar equipos de m├ís de 140 colaboradores. Formaci├│n acad├®mica robusta con dos maestr├¡as y experiencia comprobada en optimizaci├│n de ├¡ndices de mora y crecimiento acelerado de clientes.", "habilidades_tecnicas": ["Administraci├│n de cartera de 400 millones de pesos", "Cr├®dito y cobranza", "Planeaci├│n estrat├®gica", "Operaciones de cr├®dito", "Operaciones y ventas", "Seguimiento y control", "EDI (Electronic Data Interchange)", "Gesti├│n de juicios mercantiles", "An├ílisis de cr├®dito"], "posiciones_recomendadas": ["Director General de Microfinanzas", "Director Comercial Nacional - Sector Financiero", "Vicepresidente de Operaciones - SOFOM/Microcr├®ditos", "Director de Expansi├│n y Nuevos Negocios - Instituciones Financieras", "Gerente General Regional - Banca Comercial", "Director de Cr├®dito y Cobranza - Instituciones Financieras", "Consultor Senior en Microfinanzas", "Director de Riesgos y Recuperaci├│n - Sector Financiero", "Country Manager - Fintech de Microcr├®ditos"], "a├▒os_experiencia_total": 18}	2025-11-25 17:48:29.200541+00	4	1
4	cv	candidates/2025/11/Curriculum--LMND.pdf	Curriculum--LMND.pdf	CV cargado masivamente - Curriculum--LMND.pdf	1  \n Curriculum Vitae de Luis Mauricio \nNava Díaz  \n \n \nDatos Personales  \nFecha de Nacimiento: 27 de octubre de 1982  \nNacionalidad: Mexicana  \nEstado civil: Casado  Datos de contacto  \nTel. Particular: 4433113149  \nEmail: lumanadi@hotmail.com  \n Experiencia  profesional   \n \n2018 -2021  Banorte  -  Banco Mercantil del Norte  \nCargo:   Director de sucursal.  \n  Función:   Colocación de productos financieros, administración de personal y unidad de negocios, prospección \nde nuevos clientes, desarrollo de clientes actuales, seguimiento y gestión de cartera vencida, cierre \nde ventas propias y de ejecutivos a cargo, an├ílisis de crédito a empresas y personas físicas.  \n  \n2012 -2018  Banorte  -  Banco Mercantil del Norte  \nCargo:   Gerente Personas Físicas Regional  \nFunción:  Seguimiento de colocación de crédito a sucursales (nomina, auto, hipotecario y tdc ), seguimiento de  \nsaldos en captación e inversiones de cuentas personas físicas, realización de estrategias para la  \n colocación de créditos, implementación de equipo ÔÇ£fuerza especializada de ventasÔÇØ     \n capacitación a sucursales de cambios normativos y de productos, generar relaciones comerciales  \n   con agencias de autos, desarrolladores hipotecarios, empresas con servicio de nómina Banorte.  \n \n2011 -2012  Banorte  -  Banco Mercantil del Norte  \nCargo:   Ejecutivo Banca Digital  \nFunción:  Prospección de clientes externos, desarrollo de clientes actuales para la colocación de productos \ndigitales, seguimiento de colocación de sucursales a nivel regional, cierre de ventas en compañía \nde sucursales, capacitación a sucursales en actualización de  productos y normativa.  \n2010 - -2011 Banorte  -  Banco Mercantil del Norte  \nCargo: Analista Banca Digital  \nFunción:  Elaboración de contratos, seguimiento de colocación de productos digitales (TPV, \nnomina, concentradoras de pago, cajeros autom├íticos).  \n2007  -2009  Banorte  -  Banco Mercantil del Norte . \nCargo:   Cajero de Mixto - Servicios  \nFunción:  Atención  directa  al cliente  en caja , administración de chequera , colocación productos \nfinancieros.  \n2007  -2007  Ajemex S.A de C.V  \nCargo:   Ejecutivo de ventas  \n Función: Prospección de clientes mayoristas, levantamiento de pedidos, seguimiento de \nentrega  \n \n \n \n \n   \n2  \n Formación Académica   \n \n \n2001 - 2005  Licenciatura en Mercadotecnia (titulado)  \nUniversidad La Salle Morelia  \n \n \n \n  Otros cursos y seminarios  recibidos   \n \n2020  Formando nuevos lideres  \n \n2020  Curso ÔÇ£Introducción a la Ley Federal de Protección de Datos Personales en Posesión de         \nlos      Particulares  \n \n2020               Curso de  prevención de  lavado de Dinero 5.1  \n \n \n2018                An├ílisis y riesgos  de Crédito  \n      \n \n 2019  Figura 1 - Certificación de la AMIB  - por la Bolsa Mexicana de Valores  \n \n \n  \n \n  Inform├ítica   \n \nWindows, MS Office (Word, Excel, Power Point, Outlook),  \nSistemaÔÇÖs Operativos (CREA, APOLO, DIANA, ALTAMIRA)  \n \n \n \n \n \n \n \n \n \n \nLuis Mauricio Nava Díaz	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Mercadotecnia", "institucion": "Universidad La Salle Morelia", "anio_graduacion": "2005"}], "fortalezas": ["Amplia experiencia en el sector bancario (14 a├▒os en Banorte)", "Progresi├│n de carrera consistente desde posiciones operativas hasta direcci├│n", "Conocimiento integral de productos financieros (cr├®ditos, captaci├│n, inversiones, banca digital)", "Certificaci├│n AMIB vigente que valida conocimientos del mercado de valores", "Experiencia en gesti├│n de equipos y desarrollo de talento", "Habilidad para crear y mantener relaciones comerciales estrat├®gicas", "Capacidad demostrada en implementaci├│n de estrategias comerciales", "Conocimiento profundo de normativa bancaria y prevenci├│n de lavado de dinero", "Formaci├│n profesional en mercadotecnia que complementa su perfil comercial"], "areas_de_mejora": ["Incorporar certificaciones adicionales en gesti├│n de proyectos o metodolog├¡as ├ígiles", "Desarrollar habilidades en idioma ingl├®s para ampliar oportunidades en banca corporativa o internacional", "Actualizar conocimientos en transformaci├│n digital y fintech", "Obtener formaci├│n formal en alta direcci├│n (MBA o especializaci├│n ejecutiva)", "Incluir indicadores cuantitativos de logros (porcentajes de crecimiento, metas alcanzadas)", "Ampliar experiencia en banca empresarial o corporativa", "Desarrollar conocimientos en an├ílisis de datos y business intelligence"], "certificaciones": ["Certificaci├│n Figura 1 - AMIB (Asociaci├│n Mexicana de Intermediarios Burs├ítiles) - Bolsa Mexicana de Valores (2019)", "Curso Introducci├│n a la Ley Federal de Protecci├│n de Datos Personales en Posesi├│n de los Particulares (2020)", "Curso de Prevenci├│n de Lavado de Dinero 5.1 (2020)", "An├ílisis y Riesgos de Cr├®dito (2018)", "Formando Nuevos L├¡deres (2020)"], "datos_personales": {"email": "lumanadi@hotmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4433113149", "nombre_completo": "Luis Mauricio Nava D├¡az"}, "experiencia_laboral": [{"logros": ["Cierre de ventas propias y de ejecutivos a cargo", "An├ílisis de cr├®dito a empresas y personas f├¡sicas", "Gesti├│n integral de unidad de negocios"], "puesto": "Director de Sucursal", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2018-2021", "descripcion": "Colocaci├│n de productos financieros, administraci├│n de personal y unidad de negocios, prospecci├│n de nuevos clientes, desarrollo de clientes actuales, seguimiento y gesti├│n de cartera vencida"}, {"logros": ["Implementaci├│n de equipo 'fuerza especializada de ventas'", "Capacitaci├│n a sucursales de cambios normativos y de productos", "Generaci├│n de relaciones comerciales con agencias de autos, desarrolladores hipotecarios y empresas con servicio de n├│mina"], "puesto": "Gerente Personas F├¡sicas Regional", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2012-2018", "descripcion": "Seguimiento de colocaci├│n de cr├®dito a sucursales (n├│mina, auto, hipotecario y TDC), seguimiento de saldos en captaci├│n e inversiones de cuentas personas f├¡sicas"}, {"logros": ["Seguimiento de colocaci├│n de sucursales a nivel regional", "Cierre de ventas en compa├▒├¡a de sucursales", "Capacitaci├│n a sucursales en actualizaci├│n de productos y normativa"], "puesto": "Ejecutivo Banca Digital", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2011-2012", "descripcion": "Prospecci├│n de clientes externos, desarrollo de clientes actuales para la colocaci├│n de productos digitales"}, {"logros": ["Gesti├│n eficiente de contratos digitales", "Seguimiento de m├║ltiples productos digitales"], "puesto": "Analista Banca Digital", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2010-2011", "descripcion": "Elaboraci├│n de contratos, seguimiento de colocaci├│n de productos digitales (TPV, n├│mina, concentradoras de pago, cajeros autom├íticos)"}, {"logros": ["Atenci├│n al cliente de calidad", "Venta cruzada de productos financieros"], "puesto": "Cajero Mixto - Servicios", "empresa": "Banorte ÔÇô Banco Mercantil del Norte", "periodo": "2007-2009", "descripcion": "Atenci├│n directa al cliente en caja, administraci├│n de chequera, colocaci├│n productos financieros"}, {"logros": ["Desarrollo de cartera de clientes mayoristas"], "puesto": "Ejecutivo de Ventas", "empresa": "Ajemex S.A de C.V", "periodo": "2007-2007", "descripcion": "Prospecci├│n de clientes mayoristas, levantamiento de pedidos, seguimiento de entrega"}], "habilidades_blandas": ["Liderazgo", "Gesti├│n de equipos", "Prospecci├│n comercial", "Negociaci├│n", "Desarrollo de relaciones comerciales", "Capacitaci├│n y formaci├│n", "Atenci├│n al cliente", "Cierre de ventas", "Implementaci├│n de estrategias comerciales"], "resumen_profesional": "Profesional del sector bancario con 14 a├▒os de experiencia progresiva en Banorte, especializado en gesti├│n de sucursales, colocaci├│n de productos financieros y administraci├│n de equipos comerciales. Trayectoria destacada desde posiciones operativas hasta nivel directivo, con fuerte orientaci├│n a resultados comerciales. Experto en an├ílisis crediticio, desarrollo de clientes personas f├¡sicas, y productos digitales bancarios. Certificado por la AMIB y con formaci├│n continua en normativa financiera y liderazgo.", "habilidades_tecnicas": ["Windows", "MS Office (Word, Excel, Power Point, Outlook)", "Sistemas operativos bancarios (CREA, APOLO, DIANA, ALTAMIRA)", "An├ílisis de cr├®dito", "Colocaci├│n de productos financieros", "Gesti├│n de cartera vencida", "Productos digitales bancarios"], "posiciones_recomendadas": ["Director Regional de Sucursales", "Director Comercial de Banca Personas", "Gerente de Divisi├│n Territorial", "Director de Banca Digital", "Subdirector de Red de Sucursales", "Director de Desarrollo Comercial", "Gerente de Regi├│n Banca Minorista", "Director de Experiencia del Cliente en Banca", "Consultor Senior en Estrategia Bancaria", "Director de Ventas Institucionales"], "a├▒os_experiencia_total": 14}	2025-11-25 17:53:28.572929+00	6	7
7	cv	candidates/2025/11/CVJULIANCORTESRODRIGUEZ.pdf	CVJULIANCORTESRODRIGUEZ.pdf	CV cargado masivamente - CVJULIANCORTESRODRIGUEZ.pdf	JULIAN CORTES RODRIGUEZ\nMichoac├ín  57337\njuliancortesrodriguez9_gmk@indeedemail.com\n4251404837\nMorelia\nDispuesto a trasladarse a: cualquier parte\nExperiencia laboral\nCoordinador de oficinas en desarrollo\nQualitas Compañia de Seguros\nenero 2024 - septiembre 2024\nLlevar a cabo el seguimiento de ventas de diferentes oficinas, así mismo como la visita periódicamente.\nJEFE DE VENTAS\nSIDRAL AGA -LOBARDIA\ndiciembre 2021 - diciembre 2023\nGERENTE ADMINISTRATIVO\nAGR├ìCOLA LOMBARDIA SA DE CV\nenero 2019 - diciembre 2021\nMOTIVO DE SEPARACION: TERMINO DE CONTRATO\nJEFE INMEDIATO: JUAN PABLO\nGERENTE SERVICIOS FINANCIEROS\nBANCO AZTECA\nenero 2013 - julio 2018\nMOTIVO DE SEPARACION: CAMBIO DE PUESTO\nTEL├ëFONO: 4433090611 HERN├üN DANILO OLIVOS\nEducación y formación\nLICENCIADO EN ADMINISTRACION Y FINANZAS en RIESGO FINANCIERO Y\nCOMERCIO EXTERIOR\nHabilidades, conocimientos e idiomas\nÔÇóNOMBRE: JULIAN CORTES RODRIGUEZ\nFECHA DE NACIMIENTO: 04 DE FEBRERO\n1992\nCURP: CORJ920204HMNRDL03\nRFC: CORJP20204KY1\nCARRERA: LIC. ADMINISTRACI├ôN Y\nFINANZAS (TITULADO)\nLOCALIDAD TACAMBARO DE CODALLOS\nFECHA O8/03/2024\nT ELEFONO: 4251404837 (TAMBIEN SE PUEDE LLAMAR POR W.)\nCORREO: CORTESFR2013@GMAIL.COM	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Administraci├│n y Finanzas con especialidad en Riesgo Financiero y Comercio Exterior", "institucion": "No especificada", "anio_graduacion": "Titulado - a├▒o no especificado"}], "fortalezas": ["Amplia experiencia en gesti├│n financiera y administrativa", "Trayectoria progresiva en puestos de liderazgo", "Experiencia diversificada en m├║ltiples sectores (financiero, agr├¡cola, bebidas, seguros)", "Formaci├│n acad├®mica s├│lida y titulado", "Disponibilidad para trasladarse", "Experiencia en gesti├│n de equipos y coordinaci├│n de oficinas"], "areas_de_mejora": ["Falta de detalle en logros cuantificables en experiencias laborales", "No se especifican certificaciones adicionales o capacitaciones recientes", "Ausencia de idiomas adicionales (ingl├®s u otros)", "Falta informaci├│n sobre herramientas tecnol├│gicas y software especializado", "CV requiere mejor estructura y formato profesional", "No se detallan responsabilidades espec├¡ficas en varios puestos"], "certificaciones": [], "datos_personales": {"email": "cortesfr2013@gmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4251404837", "nombre_completo": "Julian Cortes Rodriguez"}, "experiencia_laboral": [{"logros": [], "puesto": "Coordinador de oficinas en desarrollo", "empresa": "Qualitas Compa├▒├¡a de Seguros", "periodo": "enero 2024 - septiembre 2024", "descripcion": "Llevar a cabo el seguimiento de ventas de diferentes oficinas, as├¡ como realizar visitas peri├│dicamente."}, {"logros": [], "puesto": "Jefe de Ventas", "empresa": "Sidral Aga - Lombardia", "periodo": "diciembre 2021 - diciembre 2023", "descripcion": "No especificada"}, {"logros": [], "puesto": "Gerente Administrativo", "empresa": "Agr├¡cola Lombardia SA de CV", "periodo": "enero 2019 - diciembre 2021", "descripcion": "No especificada"}, {"logros": [], "puesto": "Gerente Servicios Financieros", "empresa": "Banco Azteca", "periodo": "enero 2013 - julio 2018", "descripcion": "No especificada"}], "habilidades_blandas": ["Liderazgo de equipos", "Coordinaci├│n", "Seguimiento y control", "Gesti├│n administrativa"], "resumen_profesional": "Profesional con m├ís de 11 a├▒os de experiencia en sectores financiero, comercial y seguros. Licenciado titulado en Administraci├│n y Finanzas con especialidad en Riesgo Financiero y Comercio Exterior. Trayectoria destacada en puestos gerenciales y de coordinaci├│n, con experiencia en Banco Azteca como Gerente de Servicios Financieros, gesti├│n administrativa en sector agr├¡cola, direcci├│n comercial en industria de bebidas y coordinaci├│n de oficinas en el sector asegurador. Perfil orientado a resultados con capacidad de supervisi├│n de equipos y seguimiento de objetivos comerciales.", "habilidades_tecnicas": ["Administraci├│n Financiera", "Riesgo Financiero", "Comercio Exterior", "Gesti├│n de Ventas", "Coordinaci├│n de Oficinas", "Servicios Financieros"], "posiciones_recomendadas": ["Gerente Comercial Regional", "Gerente de Sucursal Bancaria", "Director de Operaciones", "Gerente de Desarrollo de Negocios", "Coordinador Regional de Ventas", "Gerente de Administraci├│n y Finanzas", "Analista Senior de Riesgos Financieros", "Subgerente de Zona en Sector Seguros"], "a├▒os_experiencia_total": 11}	2025-11-25 19:26:27.204244+00	9	7
9	cv	candidates/2025/11/Leonardo_Albert_Cv_1_nQD4JVZ.pdf	Leonardo Albert Cv (1).pdf	CV cargado masivamente - Leonardo Albert Cv (1).pdf	LEONARDO ALBERT HERN├üNDEZ MELCHOR\nEstudiante de Desarrollo de Software Multiplataforma | Técnico en Electromec├ínica Industrial\n720 429 2027 leonardohm1904@gmail.com www.linkedin.com/in/leo-hm-2a222b250 Toluca, México\nPERFIL PROFESIONAL\nEstudiante de Desarrollo de Software Multiplataforma con una base en electromec├ínica industrial, buscando aplicar mis habilidades técnicas y \ncreativas en el desarrollo de soluciones web innovadoras. Experiencia en el desarrollo de aplicaciones web utilizando PHP, Laravel, React y \nJavaScript, así como en el manejo de bases de datos SQL y NoSQL. Apasionado por el aprendizaje continuo y la resolución de problemas, con un \nenfoque en la creación de aplicaciones eficientes y de alta calidad.\nPROYECTOS\nSistema de Gestión de Pacientes Clínicos (PHP) Lerma, México\nDesarrollador web 05/2024 - 08/2024\nDesarrollé una aplicación web completa para la gestión de pacientes en clínicas, utilizando PHP.\nImplementé funcionalidades para el registro de pacientes, historial médico, citas y gestión de expedientes.\nCreación de una interfaz de usuario intuitiva para facilitar la interacción con el sistema.\nInvernadero IoT y Sistema de Control de Pacientes (React y Laravel) Lerma, México\nDesarrollador Full-Stack 09/2024 - 12/2024\nDesarrollé un sistema IoT para la monitorización y control de un invernadero, utilizando sensores y actuadores.\nCreé una aplicación web con React para la visualización de datos del invernadero y el control remoto de dispositivos.\nRediseñé y mejoré el sistema de control de pacientes, utilizando el framework Laravel para una arquitectura m├ís robusta y escalable.\nSistema IoT de Control de Inventarios (Vite + React). Lerma, México\nDesarrollador Full-Stack 01/2025 - 04/2025\nDesarrollé un sistema IoT para el control de inventarios, que incluye la conexión de dispositivos IoT a una aplicación web.\nUtilicé Vite y React para crear una interfaz de usuario moderna y din├ímica para la gestión de inventarios.\nImplementé funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generación de informes.\nFORTALEZAS\nTrabajo en equipo\nColaboración efectiva con otros \nestudiantes en proyectos de desarrollo, \naportando ideas y conocimientos para \nlograr objetivos comunes.Aprendizaje continuo\nPasión por aprender nuevas tecnologías \ny metodologías de desarrollo, \nmanteniéndome actualizado con las \n├║ltimas tendencias en la industria.Resolución de Problemas\nCapacidad para analizar y resolver \nproblemas complejos de software y \nhardware, encontrando soluciones \neficientes y creativas.\nEDUCACI├ôN\nCONALEP Plantel Toluca Toluca, México\nElectromec├ínica Industrial 2019 - 2022\nUniversidad Tecnológica del Valle de Toluca Lerma, México\nTSU en Tecnologías de la Información ├ürea Desarrollo de Software Multiplataforma 2023 - Presente\nIDIOMAS\nEspañolNativo InglésBase\nHABILIDADES\nDesarrollo WebGestión de Bases de DatosControl de VersionesComunicación TécnicaDocumentaciónCoordinación de equipo\nNormas y est├índares de diseñoResolución de ProblemasAprendizaje ContinuoTrabajo en Equipo\nwww.enhancv.com¯ü¡Desarr ollado porÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\nÔÇó\n¯Çò ¯ÇÑ G	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "T├®cnico", "carrera": "Electromec├ínica Industrial", "institucion": "CONALEP Plantel Toluca", "anio_graduacion": "2022"}, {"nivel": "TSU", "carrera": "Tecnolog├¡as de la Informaci├│n ├ürea Desarrollo de Software Multiplataforma", "institucion": "Universidad Tecnol├│gica del Valle de Toluca", "anio_graduacion": "En curso (2023 - Presente)"}], "fortalezas": ["Capacidad de desarrollo Full-Stack con experiencia en frontend (React) y backend (PHP, Laravel)", "Experiencia pr├íctica en desarrollo de sistemas IoT con integraci├│n de sensores y actuadores", "Habilidad para crear interfaces de usuario intuitivas y modernas", "Fuerte enfoque en el aprendizaje continuo y adaptaci├│n a nuevas tecnolog├¡as", "Experiencia en gesti├│n de bases de datos SQL y NoSQL", "Capacidad para trabajar en proyectos completos desde la planificaci├│n hasta la implementaci├│n", "Formaci├│n t├®cnica diversa que combina electromec├ínica y desarrollo de software", "Habilidades de resoluci├│n de problemas complejos de software y hardware"], "areas_de_mejora": ["Nivel de ingl├®s: mejorar de b├ísico a intermedio-avanzado para acceder a m├ís recursos y oportunidades", "Experiencia laboral profesional: transitar de proyectos acad├®micos a entornos empresariales reales", "Certificaciones profesionales en tecnolog├¡as clave (React, Laravel, AWS, etc.)", "Experiencia en metodolog├¡as ├ígiles y herramientas de gesti├│n de proyectos", "Portafolio en l├¡nea o GitHub m├ís robusto con proyectos documentados", "Conocimientos en testing y calidad de software", "Experiencia con servicios en la nube (AWS, Azure, Google Cloud)", "Completar la carrera de TSU para obtener el t├¡tulo oficial"], "certificaciones": [], "datos_personales": {"email": "leonardohm1904@gmail.com", "ciudad": "Toluca", "estado": "M├®xico", "telefono": "720 429 2027", "nombre_completo": "Leonardo Albert Hern├índez Melchor"}, "experiencia_laboral": [{"logros": ["Desarroll├│ una aplicaci├│n web completa para la gesti├│n de pacientes en cl├¡nicas utilizando PHP", "Implement├│ funcionalidades para el registro de pacientes, historial m├®dico, citas y gesti├│n de expedientes", "Cre├│ una interfaz de usuario intuitiva para facilitar la interacci├│n con el sistema"], "puesto": "Desarrollador Web", "empresa": "Proyecto Acad├®mico", "periodo": "05/2024 - 08/2024", "descripcion": "Sistema de Gesti├│n de Pacientes Cl├¡nicos desarrollado con PHP para la gesti├│n de pacientes en cl├¡nicas"}, {"logros": ["Desarroll├│ un sistema IoT para la monitorizaci├│n y control de un invernadero, utilizando sensores y actuadores", "Cre├│ una aplicaci├│n web con React para la visualizaci├│n de datos del invernadero y el control remoto de dispositivos", "Redise├▒├│ y mejor├│ el sistema de control de pacientes, utilizando el framework Laravel para una arquitectura m├ís robusta y escalable"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "09/2024 - 12/2024", "descripcion": "Desarrollo de Invernadero IoT y Sistema de Control de Pacientes utilizando React y Laravel"}, {"logros": ["Desarroll├│ un sistema IoT para el control de inventarios con conexi├│n de dispositivos IoT a una aplicaci├│n web", "Utiliz├│ Vite y React para crear una interfaz de usuario moderna y din├ímica para la gesti├│n de inventarios", "Implement├│ funcionalidades para el registro de productos, seguimiento de stock, alertas de inventario bajo y generaci├│n de informes"], "puesto": "Desarrollador Full-Stack", "empresa": "Proyecto Acad├®mico", "periodo": "01/2025 - 04/2025", "descripcion": "Sistema IoT de Control de Inventarios desarrollado con Vite + React"}], "habilidades_blandas": ["Trabajo en equipo", "Colaboraci├│n efectiva", "Aprendizaje continuo", "Resoluci├│n de problemas", "Comunicaci├│n t├®cnica", "Coordinaci├│n de equipo", "An├ílisis de problemas complejos", "Creatividad"], "resumen_profesional": "Estudiante de Desarrollo de Software Multiplataforma con formaci├│n t├®cnica en electromec├ínica industrial, enfocado en el desarrollo de soluciones web innovadoras. Cuenta con experiencia pr├íctica en el desarrollo de aplicaciones web utilizando tecnolog├¡as modernas como PHP, Laravel, React y JavaScript, con especializaci├│n en sistemas IoT. Ha demostrado capacidad para desarrollar proyectos completos desde la concepci├│n hasta la implementaci├│n, incluyendo sistemas de gesti├│n cl├¡nica, control de invernaderos y gesti├│n de inventarios. Destaca por su pasi├│n por el aprendizaje continuo y la resoluci├│n creativa de problemas t├®cnicos complejos.", "habilidades_tecnicas": ["PHP", "Laravel", "React", "JavaScript", "Vite", "SQL", "NoSQL", "Desarrollo Web", "IoT", "Gesti├│n de Bases de Datos", "Control de Versiones", "Normas y est├índares de dise├▒o", "Documentaci├│n"], "posiciones_recomendadas": ["Desarrollador Junior Full-Stack", "Desarrollador Web Junior (PHP/Laravel)", "Desarrollador Frontend Junior (React)", "Desarrollador de Aplicaciones IoT Junior", "Programador Web Junior", "Desarrollador de Software Junior", "Practicante de Desarrollo de Software", "Desarrollador Junior de Sistemas de Gesti├│n", "T├®cnico Programador", "Asistente de Desarrollo de Software"], "a├▒os_experiencia_total": 1}	2025-11-25 19:58:38.924399+00	8	7
10	cv	candidates/2025/11/CV_Eliezer.pdf	CV_Eliezer.pdf	CV cargado masivamente - CV_Eliezer.pdf	| www.occ.com.mxELIEZER GODINEZ RAMOS\nTorreón, Coahuila\n(452) 100 1994\neliezer.godinezr@gmail.com\nExperiencia profesional\n- Gerente divisional de operaciones/Comercial en Unimex Digital SA de CV\nnoviembre 2021 - Actual\nPlanificación y ejecución de Estrategias Comerciales y marketing.\n Desarrollo de Productos Digitales \n* Garantizar la disponibilidad de los recursos, staff, incentivos y estructura organizacional para asegurar un\ncrecimiento sustentable.\nAsegurar que el equipo conozca y opere bajo la metodología establecida para obtener un crecimiento\nsustentable de la cartera.\nAnticipar y manejar eficazmente riesgos y problemas operativos para mitigar su impacto mediante planes de\nacción.\nHacer revisiones con el Gerente Regional para asegurar el seguimiento y apego al proceso establecido.\nOtros...\n- Gerente Regional en GRUPO CAPREPA SA DE CV\njulio 2020 - abril 2021\nCoordinar que se lleven a cabo los planes para cubrir las necesidades de la operación en términos de\npersonal, formando parte activa en el reclutamiento, inducción, desarrollo, desempeño, retención y nivel de\ncompromiso de los empleados en la región.\nDetectar y analizar anticipadamente los riesgos y problemas potenciales de la operación con el fin de\nestablecer planes de acción y mitigar el impacto en la región. \nImplementar en toda la región los est├índares de servicio al cliente\n- Gerente divisional de operaciones en PROVIDENT FINANCIERA\njunio 2016 - mayo 2020\nEstablecer y alcanzar el presupuesto de Crecimiento Neto y Cobranza y objetivos de desempeño para\nasegurar una administración sustentable del Presupuesto total de la Organización y lograr el crecimiento y\nrentabilidad del producto.\nDiseñar e implementar planes de negocio considerando crédito, marketing, gente, desempeño y factores\nexternos para alcanzar los objetivos de ventas y cobranza, maximizar los niveles de servicio al cliente,\nmejorar la reputación de la compañía y gestionar la calidad\n- Gerente distrital en AT&T\nseptiembre 2015 - junio 2016\nGERENTE DISTRITAL AT&T MEXICO | Mich \nEstar a cargo de la región asignada y trabajar alineado a los objetivos estratégicos de negocio con el fin de\nimplementar planes para optimizar el desempeño de la región, obtener los resultados esperados y asegurar\nel desarrollo sustentable de la misma.\nCoordinar que se lleven a cabo los planes para cubrir las necesidades de la operación en términos de\npersonal, formando parte activa en el reclutamiento, inducción, desarrollo, desempeño, retención y nive\n| www.occ.com.mxObjetivo profesional\nPuesto: Director comercial\nContribuir de manera profesional al desarrollo y crecimiento alineado a la mística de la empresa.\nHabilidades\nInglés conversacional, Experiencia en sector financiero, Sistema intelisis, Manejo de sindicato, Desarrollo de\nequipos de trabajo, Tiempos y movimientos, Manejo de KPI'S, Experiencia en consultoras, Proyectos de\nmejora, Sistema de gestión, Centro de servicios compartidos, Estrategias de promoción de productos\nFinancieros, Seguros de gastos médicos mayores, Administración de personal: 1 año (Deseable),\nAdministración de inventarios: 1 año (Deseable), Técnica de ventas, Elaboración de presupuestos, An├ílisis e\ninterpretación de estados de resultados, Administración por resultados, Seguridad de Alimentos, Indicadores\nOperativos, Gestión de equipos, Venta productos financieros, Sucursal bancaria, Distribución y tr├ífico,\nAdministración de objetivos, Creditos Empresariales, Arrendamiento puro, Créditos Empresariales, Estrategia\nde venta, Mercados internacionales, Conocimiento en contabilidad, Conocimiento en finanzas, Manejo de\nexcel, Profesionista terminada, Ventas telefónicas, Cartera y Facturación, Conciliaciones / Legales,\nOperaciones Bancarias, Trabajo bajo presión, Solución de problemas, Planeación estratégica, Cobranza en\ncampo, Indicadores de desempeño, MANEJO DE PERSONAL EJECUTIVO, Herramientas de e-commerce,\nDESARROLLO DE PRODUCTOS, MICROFINANZAS, SOFOM, Elabora planes de genración de demanda y\nlos objetivos de venta de todas las rutas de su región, Generación de demanda y elaboración de objetivos de\nventa de todas las rutas de su región, Aplicación de técnicas de segmentación, Planeación de tiempo en\ncampo, Venta de cartera, Creditos Grupales, Seguros de vida, Finanzas y contabilidad, Presupuesto anual,\nManejo de valores y efectivo, Innovación, Servicio al cliente, Venta, Administración de Fondos de Inversión,\nCertificación AMIB 3, Habilidades gerenciales y de liderazgo, Procedimientos administrativos, Habilidad de\norganización, Habilidad de organización, Procedimientos administrativos, Habilidades gerenciales y de\nliderazgo, Telecomunicaciones y redes, Toma de decisiones, Organización trabajo en equipo, Gestionar\nproyectos, Implementación de ERP, Implementación de procesos, Estandarizar de procesos productivo,\nPresupuestos, Desarrollo de plan de marketing, Implemetación y uso estratégico del CRM, Desarrollo de\nestrategias comerciales, Pensamiento estratégico, Crm y erp, Ferretero, Estrategia comercial, Operación,\nAn├ílisis de información, Abastecimiento, Giro Textil, Logisitica, Apertura de mercado, Cobranza, Compañias\nde ventas masivas, Administración de canales de venta, Modelos de dirección y gestión comercial, Control\nde gestión, Niveles organizacionales similares o cinco años a nivel jefatura en un ├írea funcional de una\nempresa, Control de inventarios, Manejo layout, Dirección de equipos de trabajo, Dominio del autoservicio,\nBanca empresarial, Banca empresarial, Licenciatura concluida, Manejo y diseño de productos financieros,\nMarcos regulatorios, Finanzas corporativas, Operaciones y ventas, Gestión de personal, Planogramas,\nDesarrollo de personal, Inventarios, Manejo de gerentes comerciales, Experiencia colocando creditos,\nManejo de varias sucursales, Alianzas estratégicas, Dominio de indicadores comerciales, Manejo de office,\nCoordinación de equipos de trabajo, Manejo de operación de tiendas, Créditos individuales, Comunicación,\nGestionar equipos de trabajo, Experiencia en empresas de prestamos arrendatarios, Experiencia en puestos\ndirectivos, Enfoque a resultados, Enfoque a resultados, Administración y control, Apego a políticas y\nprocedimientos, Contpaq, Contabilidad, Cuentas por cobrar, Contpaq, Experiencia mínima de 5 años como\ngerente de operaciones (preferentemente de servicios), Trabajo bajo procedimientos, Trabajo bajo procesos,\nVentas b2b, Llamadas en frío, Ventas b2b, Prospección con medios electrónicos, Planear y programar visitas\na clientes prospectos, Cierre de ventas prospectación de clientes, Tener automóvil, Manejo de almacén, En\nlogística, Experiencia en ramo inmobiliario, Thinkcell, Ticketing, Crm, Crédito y cobranza, Mercado agricola,\n| www.occ.com.mxVentas técnicas, Office intermedio, Administración de personal, ├ìngles, Dominio de excel, Wms o afin,\nManejo de almacenes, Creditoy cobranza, Conocimiento operación de rutas de detalle, Negociacion,\nHabilidades comerciales, Conocimientos financieros, Franquicias, Cartera de clientes, Financiera, Sofom,\nRegulaciones ante cnbv, Regulaciones ante conducef, Startup, Estrategia de ventas, Cambaceo, Estrategias\ncomerciales, Agroquímicos, Agronomía, Afore, Multinivel, Trabajo en campo, Inglés intermedio avanzado,\nLíder de ventas, Experiencia en ventas, Líder de ventas, Idiomas inglés, Herramientas de planeación\n(kanban, Estrategias de venta, Gestión de equipos de operación, Microfinanzas, Office avanzado,\nComunicación efectiva, Desarrollo comercial, Gestión administrativa y manejo de personal, Inglés intermedio,\nExperiencia en colocación de crédito grupal, Recuperación de cartera, Pymes, Relaciones comerciales,\nLiderazgo, Colocación de crédito automotriz, Buro de crédito, Visita a agencias automotrices\nEducación\n- Universidad Tecmilenio\n2022 - Actual\nMaestría\n- Universidad del Valle de Atemajac\n2005 - 2006\nMaestría\n- Instituto de Ciencias y Estudios Superiores de Michoac├ín\n2001 - 2004\nEstudios Universitarios - titulado\nIdiomas\nInglés B├ísico\nLiga de currículo\nhttps://www.occ.com.mx/empresas/candidatos/cv/16725844?o=4&utm_source=pdf	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B├ísico-Conversacional", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad Tecmilenio", "anio_graduacion": "En curso (2022-Actual)"}, {"nivel": "Maestr├¡a", "carrera": "No especificada", "institucion": "Universidad del Valle de Atemajac", "anio_graduacion": "2006"}, {"nivel": "Licenciatura", "carrera": "No especificada", "institucion": "Instituto de Ciencias y Estudios Superiores de Michoac├ín", "anio_graduacion": "2004"}], "fortalezas": ["Amplia experiencia en gesti├│n comercial y operativa a nivel gerencial divisional y regional", "S├│lido conocimiento del sector financiero, microfinanzas y productos crediticios", "Capacidad demostrada para desarrollar e implementar estrategias comerciales exitosas", "Experiencia en gesti├│n integral de equipos (reclutamiento, desarrollo, retenci├│n)", "Habilidad para an├ílisis financiero y administraci├│n de presupuestos complejos", "Manejo avanzado de KPI's e indicadores de desempe├▒o", "Experiencia en transformaci├│n digital y desarrollo de productos digitales", "Capacidad para gestionar m├║ltiples regiones y equipos simult├íneamente", "Conocimiento de marcos regulatorios financieros (CNBV, CONDUSEF)", "Formaci├│n acad├®mica con dos maestr├¡as"], "areas_de_mejora": ["Nivel de ingl├®s b├ísico-conversacional, limitado para posiciones corporativas multinacionales", "Falta de especificaci├│n de las ├íreas de estudio de sus maestr├¡as", "Experiencia relativamente corta en algunas posiciones (menos de 1 a├▒o en Grupo Caprepa)", "CV extenso con demasiadas habilidades listadas que dificulta identificar competencias core", "Ausencia de logros cuantificables espec├¡ficos (porcentajes, cifras, m├®tricas concretas)", "Falta de certificaciones adicionales en gesti├│n de proyectos o metodolog├¡as ├ígiles", "Necesidad de mayor exposici├│n internacional o en empresas globales"], "certificaciones": ["Certificaci├│n AMIB 3"], "datos_personales": {"email": "eliezer.godinezr@gmail.com", "ciudad": "Torre├│n", "estado": "Coahuila", "telefono": "(452) 100 1994", "nombre_completo": "Eliezer Godinez Ramos"}, "experiencia_laboral": [{"logros": ["Garantizar disponibilidad de recursos para crecimiento sustentable", "Implementaci├│n de metodolog├¡a para crecimiento sustentable de cartera", "Manejo eficaz de riesgos y problemas operativos mediante planes de acci├│n"], "puesto": "Gerente Divisional de Operaciones/Comercial", "empresa": "Unimex Digital SA de CV", "periodo": "noviembre 2021 - Actual", "descripcion": "Planificaci├│n y ejecuci├│n de estrategias comerciales y marketing. Desarrollo de productos digitales. Gesti├│n de recursos, staff, incentivos y estructura organizacional."}, {"logros": ["Implementaci├│n de est├índares de servicio al cliente en toda la regi├│n", "Gesti├│n integral del talento humano", "Mitigaci├│n de impactos operativos mediante detecci├│n anticipada de riesgos"], "puesto": "Gerente Regional", "empresa": "Grupo Caprepa SA de CV", "periodo": "julio 2020 - abril 2021", "descripcion": "Coordinaci├│n de planes operativos, gesti├│n de personal (reclutamiento, inducci├│n, desarrollo, desempe├▒o y retenci├│n). An├ílisis de riesgos y establecimiento de planes de acci├│n."}, {"logros": ["Administraci├│n sustentable del presupuesto organizacional", "Logro de crecimiento y rentabilidad del producto", "Maximizaci├│n de niveles de servicio al cliente y mejora de reputaci├│n"], "puesto": "Gerente Divisional de Operaciones", "empresa": "Provident Financiera", "periodo": "junio 2016 - mayo 2020", "descripcion": "Establecimiento y alcance de presupuesto de crecimiento neto y cobranza. Dise├▒o e implementaci├│n de planes de negocio considerando cr├®dito, marketing, gente y desempe├▒o."}, {"logros": ["Alineaci├│n a objetivos estrat├®gicos de negocio", "Optimizaci├│n del desempe├▒o regional", "Desarrollo sustentable de la regi├│n"], "puesto": "Gerente Distrital", "empresa": "AT&T", "periodo": "septiembre 2015 - junio 2016", "descripcion": "Responsable de regi├│n asignada, implementaci├│n de planes para optimizar desempe├▒o regional. Coordinaci├│n de reclutamiento, inducci├│n, desarrollo y retenci├│n de personal."}], "habilidades_blandas": ["Liderazgo", "Trabajo bajo presi├│n", "Soluci├│n de problemas", "Planeaci├│n estrat├®gica", "Pensamiento estrat├®gico", "Toma de decisiones", "Comunicaci├│n efectiva", "Trabajo en equipo", "Organizaci├│n", "Enfoque a resultados", "Negociaci├│n", "Servicio al cliente", "Gesti├│n de equipos", "Desarrollo de personal", "Habilidades gerenciales", "Innovaci├│n", "Apego a pol├¡ticas y procedimientos"], "resumen_profesional": "Profesional con 9 a├▒os de experiencia en posiciones gerenciales de alto nivel en sectores financiero, telecomunicaciones y servicios digitales. Especializado en gesti├│n de operaciones comerciales, desarrollo de estrategias de negocio, administraci├│n de productos financieros y liderazgo de equipos multidisciplinarios. Amplia experiencia en microfinanzas, colocaci├│n de cr├®ditos, cobranza y desarrollo de productos digitales. Con dos maestr├¡as y certificaciones en el sector financiero, ha demostrado capacidad para alcanzar objetivos de crecimiento, rentabilidad y optimizaci├│n operativa en diferentes regiones y organizaciones.", "habilidades_tecnicas": ["Sistema Intelisis", "Manejo de KPI's", "Excel avanzado", "CRM y ERP", "Implementaci├│n de ERP", "WMS", "Office avanzado", "Contpaq", "Contabilidad y Finanzas", "An├ílisis e interpretaci├│n de estados financieros", "Elaboraci├│n de presupuestos", "Manejo de valores y efectivo", "Sistema de gesti├│n", "Herramientas de e-commerce", "ThinkCell", "Ticketing", "Planogramas", "Control de inventarios", "Administraci├│n de Fondos de Inversi├│n", "Certificaci├│n AMIB 3", "Bur├│ de cr├®dito", "Cr├®ditos empresariales y grupales", "Arrendamiento puro", "Productos financieros", "Microfinanzas SOFOM", "Marcos regulatorios CNBV y CONDUSEF"], "posiciones_recomendadas": ["Director Comercial", "Director de Operaciones", "Gerente General Regional", "Director de Desarrollo de Negocios", "VP de Operaciones Comerciales", "Director de Estrategia Comercial", "Gerente General de Microfinanzas", "Director de Productos Financieros", "Director Regional de Ventas", "COO (Chief Operating Officer) en empresas medianas", "Director de Transformaci├│n Digital", "Gerente General de SOFOM o Financiera"], "a├▒os_experiencia_total": 9}	2025-11-26 23:25:32.916964+00	11	7
11	cv	candidates/2025/11/CV_JING_2025.pdf	CV_JING_2025.pdf	CV cargado masivamente - CV_JING_2025.pdf	JOEL IV ├üN  \nN├Ü├æEZ GUTI ├ëRREZ  \nLICENCIADO EN MERCADOTECNIA  Teléfono:  (479) 208 2874  \nemail:   ivanunezg@icloud.com   \nCiudad:   León, Guanajuato.  \nLinkedIn:  https://mx.linkedin.com/in/ivanunezg  \n \nRES├ÜMEN PROFESIONAL  \n \nSoy un líder estratégico con experiencia en la gestión de operaciones, ventas, crédito, cobranza y \ncapital humano. A lo l argo de mi carrera, he impulsado el crecimiento y la rentabilidad de diversas \nempresas mediante la optimización de procesos, la creación de equipos de alto rendimiento y la \nimplementación de estrategias innovadoras orientadas a resultados. Tengo un histori al comprobado \nen la mejora de la eficiencia operativa y en el desarrollo de equipos enfocados en el cumplimiento \nde metas comerciales.  \n \nMi enfoque est├í en el crecimiento organizacional, la transformación digital y la innovación de \nmodelos de negocio. Me ap asiona enfrentar desafíos, compartir conocimientos y potenciar el talento \nhumano para generar un impacto positivo y sostenible en las empresas.  \n \nEXPERIENCIA PROFESIONAL  \n \nCREDIEXPRESS    DIRECTOR GENERAL  \nCASA DE EMPE├æO    Septiembre 2024  -  Presente  \n \nComo Director General en Credi Express, mi objetivo es asegurar el crecimiento y la rentabilidad a \ntravés de una gestión estratégica y eficiente. Administro el P&L para garantizar un equilibrio óptimo \nentre ingresos y costos, liderando iniciativas que optimizan la operación y mejoran la experiencia del \ncliente.  \n \nLogros clave:  \n \nÔÇó Implementación de Sistema de Gestión de Calidad:  Introduje un sistema de gestión basado en \nla norma ISO 9001 -2015, lo que nos permitió optimizar los procesos y mejorar la eficiencia \noperativa, resultando en un crecimiento sostenido de la rentabilidad y un notable incremento \nen la cartera de clientes act ivos. \n \nÔÇó Desarrollo y Retención de Talento:  Implementé estrategias para reducir la rotación de personal \nen un 70% en el ├║ltimo trimestre mediante programas de desarrollo profesional, cultura \norganizacional y un enfoque integral en la retención de talento cla ve. \n \nÔÇó Diseño de Esquema de Compensación Variable:  Creé un esquema de compensación basado \nen la rentabilidad de la empresa, incentivando el desempeño y alineando los intereses del \nequipo con los objetivos estratégicos de la organización.  \n \nÔÇó Optimización de la Estructura Operativa:  Llevé a cabo el cierre estratégico de sucursales no \nrentables y redefiní el plan de expansión, asegurando que la presencia en el mercado fuera \nm├ís eficiente y rentable.  \n \nÔÇó Determinación y Monitoreo de KPI's:  Definí e implementé métricas  clave para medir el \ndesempeño de la operación, cambiando la medición de mensual a semanal para tener un \ncontrol m├ís cercano y ├ígil. Este ajuste nos permitió tomar decisiones m├ís r├ípidas, mejorar la \neficiencia y adaptarnos mejor a los cambios del mercado, lo que resultó en un desempeño \nm├ís sólido y consistente.  \n \nPROVIDENT M├ëXICO    GERENTE DIVISIONAL DE OPERACIONES  \nSERVICIOS FINANCIEROS   Marzo 2020  -  Julio 2022  \n \nEn mi rol como Gerente Divisional de Operaciones, mi enfoque estuvo en garantizar la rentabilidad y \nel crecimiento sostenido de la empresa. Administré el P&L, logrando un equilibrio eficiente entre \nventas y cobranza, lo que permitió una optimización de los recursos financieros y operativos.  \n \nLogros clave:  \n \nÔÇó Control de Costos y Eficiencia Op erativa:  Desarrollé e implementé estrategias de control de \ncostos en sucursales, mejorando la eficiencia operativa sin afectar la calidad del servicio, lo \nque contribuyó a la optimización de recursos.  \n \nÔÇó Mejora del Clima Laboral y Retención de Talento:  Implementé planes de retención que \nfortalecieron el clima laboral, mejorando el compromiso del equipo y su desempeño.  \n \nÔÇó Crecimiento y Expansión:  Logramos aumentar la cartera de clientes en m├ís de 1,200 nuevos \nusuarios, abrir nuevas secciones estrat égicas y mejorar la recuperación de cartera en +11.4pp.  \n \nÔÇó Reducción de Rotación de Personal:  Logré una rotación de personal del 0% en 2022, \nconsolidando equipos comprometidos y alineados con los objetivos de la empresa.  \n \n \n \nGRUPO 4NR     DIRECTOR DE OPERACIONES Y NUEVOS NEGOCIOS  \nCOMERCIAL Y SERVICIOS   Septiembre 2015  -  Febrero 2020  \n \nComo Director de Operaciones y Nuevos Negocios, fui responsable de identificar, diseñar y lanzar \nnuevas unidades de negocio. Mi principal objetivo fue asegurar que cada nu eva empresa fuera \nrentable, sostenible y se integrara eficazmente al portafolio de Grupo 4NR.  \n \nLogros clave:  \n \nÔÇó Desarrollo y puesta en marcha de cuatro empresas clave , en diferentes giros:  \n \no Head Hunting y coaching ejecutivo con ventas anuales de $18MDP.  \no Come rcialización de llantas y servicios automotrices, con $79MDP en facturación.  \no Bróker financiero con una cartera generada de $252MDP.  \no Promotoría de seguros con ventas de $26MDP en los primeros 6 meses.  \n \n \n \nFINANCIERA INDEPENDENCIA  COORDINADOR NACIONAL DE CR├ëDITO  \nSERVICIOS FINANCIEROS   Marzo  2002  -  Febrero 20 09 \n \nEn mi rol como Coordinador Nacional de Crédito, fui responsable de dirigir la operación centralizada \nde las ├íreas clave del proceso de crédito, incluyendo An├ílisis Documental, Verificación Telefónic a y \nDictaminación de Verificación Física. Mi objetivo principal fue asegurar que los procesos cumplieran \ncon los est├índares de asertividad, tiempo de respuesta, calidad y productividad.  \n \n \n \nLogros clave:  \n \nÔÇó Optimización de procesos: Implementé mejoras que generaron un ahorro de $1M al mes en \ncostos operativos solo en las ├íreas bajo mi responsabilidad. Esta optimización permitió reducir \nlos tiempos de proceso en un 87%, logrando resolver los créditos en un promedio de solo 5 \nhoras.  \nÔÇó Gestión del equipo y capac itación: Seleccioné y entrené al personal operativo en cada ├írea, \nasegurando un proceso continuo de capacitación que mejoró la eficiencia y el rendimiento \ndel equipo.  \nÔÇó Mejora de la experiencia del cliente: Diseñé guiones y pantallas para las campañas \ntelefó nicas, lo que mejoró la calidad de las interacciones con los clientes y agilizó el proceso \nde aprobación de créditos.  \nÔÇó An├ílisis y toma de decisiones: Generé informes y an├ílisis para identificar tendencias y cargas \nde trabajo, lo que permitió optimizar tiemp os y costos, adem├ís de proponer mejoras en la \nestructura de incentivos y el presupuesto anual.  \nÔÇó Migración operativa: Participé activamente en la creación y migración del modelo operativo \nen Aguascalientes, lo que permitió una expansión eficiente y rentable de las operaciones.  \n \n \nEXPERIENCIA ADICIONAL  \n \nÔÇó Invercap Afore SA de CV  ÔÇó Gerente de Ventas (2014 - 2015)  \nÔÇó Consupago SA de CV SFOL  ÔÇó Gerente Regional de Ventas (2010 - 2014)  \nÔÇó Prime Equity Solutions, Inc.  (Fresno, CA. US) ÔÇó Gerente General (2009 - 2010)  \nÔÇó BanCrecer SA de CV  ÔÇó Cajero Principal (2001 - 2002)  \nÔÇó Operadora de Espect├ículos y Atracciones Turísticas SA de CV  ÔÇó Cajero (2000 - 2001)  \nÔÇó F├íbricas de Francia (DILISA SA de CV)  ÔÇó Cajero  -  Vendedor (1999 - 2000)  \n \n \nCONSULTORIA Y DESARROLLO DE NEGOCIOS  \n \nCon experiencia en consultoría estratégica, he trabajado en el diseño, fortalecimiento y expansión \nde microfinancieras y equipos comerciales, desarrollando e implementando estrategias clave para \nmejorar ventas, cobr anza y operaciones. Mi enfoque ha sido consolidar modelos de negocio \nsostenibles y rentables, siempre con la mira puesta  en el crecimiento y la rentabilidad.  \n \nLogros clave:  \n \nÔÇó Desarrollo de productos financieros:  Diseñé e implementé productos financieros inn ovadores, \ncomo créditos PYME y financiamiento con garantía hipotecaria, adaptados a las necesidades \ndel mercado.   \n \nÔÇó Estrategias operativas:  Creé y estructuré modelos operativos eficientes para instituciones \nfinancieras en expansión, mejorando la productividad y reduciendo costos.   \n \nÔÇó Posicionamiento de entidad financiera:  Logré posicionar una nueva entidad financiera en el \nmercado, alcanzando u na cartera de 1,000 clientes activos y una colocación superior a \n$3.5MDP en su primer año.  \n \nÔÇó Capacitación de equipos:  Diseñé y lideré programas de capacitación y desarrollo de equipos \ncomerciales y de cobranza, impulsando la productividad y rentabilidad.  \n \n \nFORMACI├ôN ACAD├ëMICA  \n \nLICENCIATURA EN MERCADOTECNIA  \nUNIVERSIDAD DE LEON (2001  -  2006)  \n \nDIPLOMADO EN DESARROLLO DE HABILIDADES GERENCIALES  \nHARVARD BUSINESS SCHOOL (2005)  \n \nDIPLOMADO EN GESTI├ôN ESTRAT├ëGICA EMPRESARIAL  \nUVEG (2023)  \n \nSOFTWARE  \nÔÇó Paquetería Office   \nÔÇó Diseño WEB   \nÔÇó CRM   \nÔÇó ERP  \n \nIDIOMAS  \nÔÇó Inglés (lectura 80%, escritura 60%, escucha 60%, hablado 30%).  \n \nCOMPETENCIAS  \nÔÇó Liderazgo   \nÔÇó Comunicación efectiva  \nÔÇó Toma de decisiones estratégicas  \nÔÇó Orientación a resultados  \nÔÇó Proactividad  \nÔÇó Tolerancia a la frustración	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "Intermedio (lectura 80%, escritura 60%, escucha 60%, hablado 30%)", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Mercadotecnia", "institucion": "Universidad de Le├│n", "anio_graduacion": "2006"}, {"nivel": "Diplomado", "carrera": "Desarrollo de Habilidades Gerenciales", "institucion": "Harvard Business School", "anio_graduacion": "2005"}, {"nivel": "Diplomado", "carrera": "Gesti├│n Estrat├®gica Empresarial", "institucion": "UVEG", "anio_graduacion": "2023"}], "fortalezas": ["Amplia experiencia en direcci├│n general y gesti├│n estrat├®gica de negocios", "Historial comprobado en el desarrollo y lanzamiento exitoso de nuevas unidades de negocio", "Excelentes resultados en optimizaci├│n de costos y mejora de rentabilidad", "Capacidad demostrada para reducir rotaci├│n de personal y mejorar clima laboral", "Experiencia s├│lida en el sector financiero y servicios", "Habilidad para implementar sistemas de gesti├│n de calidad y procesos", "Enfoque orientado a resultados con m├®tricas cuantificables", "Liderazgo transformacional y desarrollo de equipos de alto rendimiento", "Versatilidad para trabajar en diferentes industrias y modelos de negocio", "Experiencia internacional (Estados Unidos)"], "areas_de_mejora": ["Nivel de ingl├®s hablado (30%) limita oportunidades en empresas multinacionales", "Podr├¡a beneficiarse de certificaciones internacionales en gesti├│n de proyectos (PMP, Six Sigma)", "Actualizaci├│n en herramientas digitales y tecnolog├¡as emergentes (IA, Big Data, Analytics avanzado)", "Certificaciones espec├¡ficas del sector financiero podr├¡an fortalecer perfil", "Desarrollo de habilidades en transformaci├│n digital y tecnolog├¡as fintech", "Experiencia documentada en mercados internacionales es limitada", "Podr├¡a complementar con MBA o posgrado en administraci├│n o finanzas"], "certificaciones": ["Diplomado en Desarrollo de Habilidades Gerenciales - Harvard Business School (2005)", "Diplomado en Gesti├│n Estrat├®gica Empresarial - UVEG (2023)"], "datos_personales": {"email": "ivanunezg@icloud.com", "ciudad": "Le├│n", "estado": "Guanajuato", "telefono": "(479) 208 2874", "nombre_completo": "Joel Iv├ín N├║├▒ez Guti├®rrez"}, "experiencia_laboral": [{"logros": ["Implementaci├│n de Sistema de Gesti├│n de Calidad basado en ISO 9001-2015", "Reducci├│n de rotaci├│n de personal en 70% en el ├║ltimo trimestre", "Dise├▒o de esquema de compensaci├│n variable basado en rentabilidad", "Optimizaci├│n de estructura operativa con cierre estrat├®gico de sucursales no rentables", "Implementaci├│n de KPI's con monitoreo semanal para control m├ís ├ígil"], "puesto": "Director General", "empresa": "Crediexpress (Casa de Empe├▒o)", "periodo": "Septiembre 2024 - Presente", "descripcion": "Gesti├│n estrat├®gica del crecimiento y rentabilidad de la empresa, administraci├│n del P&L, optimizaci├│n de operaciones y mejora de la experiencia del cliente"}, {"logros": ["Desarrollo e implementaci├│n de estrategias de control de costos en sucursales", "Implementaci├│n de planes de retenci├│n que fortalecieron el clima laboral", "Aumento de cartera de m├ís de 1,200 nuevos clientes", "Mejora de recuperaci├│n de cartera en +11.4pp", "Logro de rotaci├│n de personal del 0% en 2022"], "puesto": "Gerente Divisional de Operaciones", "empresa": "Provident M├®xico (Servicios Financieros)", "periodo": "Marzo 2020 - Julio 2022", "descripcion": "Gesti├│n de rentabilidad y crecimiento sostenido, administraci├│n de P&L, optimizaci├│n del balance entre ventas y cobranza"}, {"logros": ["Desarrollo de empresa de Head Hunting y coaching ejecutivo con ventas anuales de $18MDP", "Lanzamiento de comercializaci├│n de llantas y servicios automotrices con $79MDP en facturaci├│n", "Creaci├│n de br├│ker financiero con cartera generada de $252MDP", "Desarrollo de promotor├¡a de seguros con ventas de $26MDP en primeros 6 meses"], "puesto": "Director de Operaciones y Nuevos Negocios", "empresa": "Grupo 4NR (Comercial y Servicios)", "periodo": "Septiembre 2015 - Febrero 2020", "descripcion": "Identificaci├│n, dise├▒o y lanzamiento de nuevas unidades de negocio rentables y sostenibles"}, {"logros": ["Generaci├│n de ahorro de $1M mensual en costos operativos", "Reducci├│n de tiempos de proceso en 87%, resolviendo cr├®ditos en promedio de 5 horas", "Selecci├│n y entrenamiento de personal operativo", "Dise├▒o de guiones y pantallas para campa├▒as telef├│nicas mejorando experiencia del cliente", "Participaci├│n en creaci├│n y migraci├│n del modelo operativo en Aguascalientes"], "puesto": "Coordinador Nacional de Cr├®dito", "empresa": "Financiera Independencia (Servicios Financieros)", "periodo": "Marzo 2002 - Febrero 2009", "descripcion": "Direcci├│n de operaci├│n centralizada de ├íreas de cr├®dito incluyendo An├ílisis Documental, Verificaci├│n Telef├│nica y Dictaminaci├│n de Verificaci├│n F├¡sica"}, {"logros": [], "puesto": "Gerente de Ventas", "empresa": "Invercap Afore SA de CV", "periodo": "2014 - 2015", "descripcion": "Gesti├│n de ventas y equipos comerciales"}, {"logros": [], "puesto": "Gerente Regional de Ventas", "empresa": "Consupago SA de CV SFOL", "periodo": "2010 - 2014", "descripcion": "Gesti├│n regional de ventas"}, {"logros": [], "puesto": "Gerente General", "empresa": "Prime Equity Solutions, Inc. (Fresno, CA. US)", "periodo": "2009 - 2010", "descripcion": "Gesti├│n general de operaciones"}, {"logros": [], "puesto": "Cajero Principal", "empresa": "BanCrecer SA de CV", "periodo": "2001 - 2002", "descripcion": "Operaciones de caja"}, {"logros": [], "puesto": "Cajero", "empresa": "Operadora de Espect├ículos y Atracciones Tur├¡sticas SA de CV", "periodo": "2000 - 2001", "descripcion": "Operaciones de caja"}, {"logros": [], "puesto": "Cajero - Vendedor", "empresa": "F├íbricas de Francia (DILISA SA de CV)", "periodo": "1999 - 2000", "descripcion": "Operaciones de caja y ventas"}], "habilidades_blandas": ["Liderazgo", "Comunicaci├│n efectiva", "Toma de decisiones estrat├®gicas", "Orientaci├│n a resultados", "Proactividad", "Tolerancia a la frustraci├│n", "Gesti├│n de equipos de alto rendimiento", "Desarrollo de talento", "Capacitaci├│n y coaching", "Pensamiento estrat├®gico", "Innovaci├│n", "Adaptabilidad", "Resoluci├│n de problemas"], "resumen_profesional": "L├¡der estrat├®gico con 25 a├▒os de experiencia en gesti├│n de operaciones, desarrollo de negocios y servicios financieros. Experto en administraci├│n de P&L, optimizaci├│n de procesos y creaci├│n de equipos de alto rendimiento. Historial comprobado en el lanzamiento de nuevas unidades de negocio rentables, implementaci├│n de sistemas de gesti├│n de calidad y reducci├│n significativa de costos operativos. Especialista en transformaci├│n organizacional, con enfoque en crecimiento sostenible, innovaci├│n de modelos de negocio y desarrollo de talento humano. Ha generado resultados impactantes incluyendo carteras superiores a $250MDP, ahorros mensuales de $1M y reducci├│n de rotaci├│n de personal hasta 70%.", "habilidades_tecnicas": ["Gesti├│n de P&L", "Administraci├│n de operaciones", "Implementaci├│n de sistemas de calidad ISO 9001-2015", "An├ílisis financiero", "Gesti├│n de cr├®dito y cobranza", "Dise├▒o de KPI's y m├®tricas", "Control de costos", "Desarrollo de productos financieros", "Paqueter├¡a Office", "Dise├▒o WEB", "CRM", "ERP", "Desarrollo de modelos de negocio", "Expansi├│n y apertura de sucursales", "Optimizaci├│n de procesos", "An├ílisis de datos y reporting"], "posiciones_recomendadas": ["Director General / CEO - Empresas PyME en crecimiento", "Director de Operaciones (COO) - Sector financiero o servicios", "Director de Nuevos Negocios - Grupos corporativos diversificados", "Gerente General - Instituciones financieras (microfinancieras, casas de empe├▒o, SOFOMs)", "Director Comercial - Empresas de servicios financieros", "Consultor Estrat├®gico Senior - Desarrollo de negocios y optimizaci├│n operativa", "VP de Operaciones - Empresas de servicios con m├║ltiples sucursales", "Director de Expansi├│n y Franquicias - Sector retail o servicios", "Country Manager - Empresas financieras en expansi├│n regional", "Director de Transformaci├│n Organizacional - Empresas en reestructuraci├│n"], "a├▒os_experiencia_total": 25}	2025-11-26 23:26:37.555991+00	12	7
12	cv	candidates/2025/11/MARTYCV.pdf	MARTY+CV.pdf	CV cargado masivamente - MARTY+CV.pdf	. \n.  \nCONTACTO  \n  BONETE 115 MORELIA 58880 MORELIA \nERANDENI    \n  4433358967    \n  marty5197148@gmail.com   \n  \nAPTITUDES  \nÔÇó Profesional en ventas  \nÔÇó Capacidad de organización  \nÔÇó Resolución de problemas  \nÔÇó Técnicas de venta  \nÔÇó Atención al cliente  \nÔÇó Habilidades sociales  \nÔÇó Responsabilidad en el trabajo  \nÔÇó Proactividad  \n MARTIN  AGUILAR FERREIRA  \n  \nProfesional altamente competente. Cuento con una probada trayectoria \nestableciendo mi visión empresarial y liderando la ejecución de estrategias \npara optimizar  procedimientos operativos y maximizar los resultados \nfinancieros.  \nCuento con sólida experiencia en ventas y liderazgo  gerencial . Ventas por Call \nCenter.  Me oriento a la dirección eficiente de las operaciones diarias y a liderar \nla estrategia empresarial, supervisando todas las funciones y garantizando el \ncumplimiento de los objetivos fijados.  \n \nFORMACI├ôN  \nLicenciatura en Administración de Empresas  : \n  03/2005 - 05/2009   \nInstituto Tecnológico de Morelia - Morelia, MIC   \nEspecialidad  en Desarrollo Empresarial y de Negocios  :  \n  03/2006 - 09/2009   \nINSTITUTO TECNOLOGICO DE MORELIA  - Morelia, MIC H. \n  \nHISTORIAL LABORAL  \n \nGerente                                                                                                                                        actual  \nPMM Mensajería   \nCoordinar  personal  \nEncargado del CEDIS Morelia  \nLlevar la contabilidad y supervisor la logística del CEDIS.  \nIncrementar las ventas y relación comercial  \nContratación de personal.   \n \nConsultor empresarial   Freelancer  \nConsultoria Uribe SA de CV                                                                                        05/2024 _ 12/20 24 \n \nÔÇó Analizar la situación de la empresa  \nÔÇó Evaluar el rendimiento de los colaboradores  \nÔÇó Identificar oportunidades de mejora  \nÔÇó Proponer soluciones concretas  \nÔÇó Establecer un plan  \n \n \nEJECUTIVO PYME EMPRESARIAL   11/2023 - 04/2024   \nBANREGIO  - MORELIA, MORELIA   \nÔÇó Colocación de préstamos  empresariales de alta gama . \nÔÇó Prospección de nuevos mercados  \nÔÇó Atención y servicio al cliente.  \nÔÇó Resolución de problemas y atención a incidencias.  \nÔÇó Coordinación y planificación de reuniones.  \nÔÇó Colaboración con los diferentes departamentos de la empresa.  \n \nCajas, Subgerente, Ejecutivo PYME, Ejecutivo SR.   Gerente  03/2000 - 07/2023   \nScotiabank - Morelia, Michoac├ín   \nÔÇó Gerente  \nÔÇó Ejecutivo de ventas  \nÔÇó Venta de seguros, auto, personales, vida PYME ,   \n\n. \n. ÔÇó Ventas por Call Center  \nÔÇó Capacitar personal  \nÔÇó Asesoría a clientes PYME Cash Magnament . \nÔÇó Supervisión del personal y promoción de un ambiente de trabajo positivo.  \nÔÇó Atención a clientes y proveedores, gestionando solicitudes, dudas y \nreclamaciones.  \nÔÇó Guiar y motivar a tu equipo hacia metas comunes.  \n \nCOORDINADOR DE PREVENTA  03/1998 - 02/2000   \nGRUPO AGA  - MORELIA, MORELIA   \nÔÇó Coordinador de preventa en campo  \nÔÇó Liderar la unidad que est├í a su cargo.  \nÔÇó Distribuir los vehículos.  \nÔÇó Controlar y aprobar la salida de vehículos.  \nÔÇó Controlar los descansos y permisos de los conductores. .  \nJEFE DE RUTAS   02/1996 - 03/1998   \nCOCA COLA FEMSA  - Morelia, Morelia   \nÔÇó Conocimientos sólidos en logística y gestión de transporte.  \nÔÇó Habilidad para planificar y coordinar actividades de transporte.  \nÔÇó Capacidad para trabajar con precisión y atención al detalle.  \nÔÇó Habilidad para resolver problemas y tomar decisiones r├ípidas.  \nÔÇó Cumplir los objetivos establecidos.  \n CAPTURISTA DE DATOS, CAJERO UNIVERSAL, OPERADOR CONTABLE   09/1990 \n- 10/1995   \nBBVA MORELIA ,  \nÔÇó Captura del cobro inmediato.  \nÔÇó Intercambio de cheques en c├ímara  de compensación . \nÔÇó Atención  a clientes  en ventanilla  \nÔÇó Recuento y manejo de efectivo  \nÔÇó Cumplir los objetivos establecidos.  \n  \nIDIOMAS  \nInglés :  B2  \n \nIntermedio avanzado  \n \n   \n  \n.	{"idiomas": [{"nivel": "Nativo", "idioma": "Espa├▒ol"}, {"nivel": "B2 - Intermedio Avanzado", "idioma": "Ingl├®s"}], "educacion": [{"nivel": "Licenciatura", "carrera": "Administraci├│n de Empresas", "institucion": "Instituto Tecnol├│gico de Morelia", "anio_graduacion": "2009"}, {"nivel": "Especialidad", "carrera": "Desarrollo Empresarial y de Negocios", "institucion": "Instituto Tecnol├│gico de Morelia", "anio_graduacion": "2009"}], "fortalezas": ["Amplia experiencia en gesti├│n bancaria y ventas empresariales (23 a├▒os en Scotiabank)", "Capacidad de liderazgo demostrada en m├║ltiples industrias", "Versatilidad profesional con experiencia en log├¡stica, consultor├¡a y operaciones", "Habilidades comerciales s├│lidas con enfoque en sector PYME", "Experiencia en transformaci├│n y optimizaci├│n de procesos", "Capacidad para capacitar y desarrollar equipos", "Conocimientos integrales desde operaciones hasta gerencia estrat├®gica"], "areas_de_mejora": ["Actualizaci├│n en certificaciones profesionales espec├¡ficas del sector", "Mejora del nivel de ingl├®s a avanzado o biling├╝e para mayores oportunidades", "Incorporaci├│n de certificaciones en metodolog├¡as ├ígiles o gesti├│n de proyectos", "Formaci├│n en herramientas digitales y tecnolog├¡a financiera (FinTech)", "Especializaci├│n en transformaci├│n digital empresarial"], "certificaciones": [], "datos_personales": {"email": "marty5197148@gmail.com", "ciudad": "Morelia", "estado": "Michoac├ín", "telefono": "4433358967", "nombre_completo": "Martin Aguilar Ferreira"}, "experiencia_laboral": [{"logros": ["Incremento de ventas y relaciones comerciales", "Gesti├│n integral de CEDIS", "Contrataci├│n y supervisi├│n de personal"], "puesto": "Gerente", "empresa": "PMM Mensajer├¡a", "periodo": "Actual", "descripcion": "Coordinaci├│n de personal, encargado del CEDIS Morelia, contabilidad y supervisi├│n log├¡stica"}, {"logros": ["Evaluaci├│n de rendimiento de colaboradores", "Identificaci├│n de oportunidades de mejora", "Establecimiento de planes estrat├®gicos"], "puesto": "Consultor Empresarial Freelancer", "empresa": "Consultoria Uribe SA de CV", "periodo": "05/2024 - 12/2024", "descripcion": "An├ílisis empresarial y propuesta de soluciones estrat├®gicas"}, {"logros": ["Prospecci├│n de nuevos mercados", "Coordinaci├│n y planificaci├│n de reuniones empresariales", "Colaboraci├│n interdepartamental"], "puesto": "Ejecutivo PYME Empresarial", "empresa": "Banregio", "periodo": "11/2023 - 04/2024", "descripcion": "Colocaci├│n de pr├®stamos empresariales de alta gama y atenci├│n a clientes"}, {"logros": ["Ventas de seguros (auto, personales, vida, PYME)", "Ventas por Call Center", "Capacitaci├│n de personal", "Asesor├¡a a clientes PYME Cash Management", "Supervisi├│n de personal y promoci├│n de ambiente laboral positivo"], "puesto": "Gerente / Ejecutivo SR / Ejecutivo PYME / Subgerente / Cajas", "empresa": "Scotiabank", "periodo": "03/2000 - 07/2023", "descripcion": "M├║ltiples posiciones en ventas, gesti├│n y liderazgo bancario"}, {"logros": ["Liderazgo de unidad operativa", "Control y distribuci├│n de veh├¡culos", "Gesti├│n de personal y conductores"], "puesto": "Coordinador de Preventa", "empresa": "Grupo AGA", "periodo": "03/1998 - 02/2000", "descripcion": "Coordinaci├│n de preventa en campo y gesti├│n de flota vehicular"}, {"logros": ["Planificaci├│n y coordinaci├│n de actividades de transporte", "Cumplimiento de objetivos operativos", "Resoluci├│n de problemas log├¡sticos"], "puesto": "Jefe de Rutas", "empresa": "Coca Cola FEMSA", "periodo": "02/1996 - 03/1998", "descripcion": "Gesti├│n log├¡stica y coordinaci├│n de transporte"}, {"logros": ["Captura de cobro inmediato", "Intercambio de cheques en c├ímara de compensaci├│n", "Cumplimiento de objetivos establecidos"], "puesto": "Capturista de Datos / Cajero Universal / Operador Contable", "empresa": "BBVA Morelia", "periodo": "09/1990 - 10/1995", "descripcion": "Operaciones bancarias, atenci├│n al cliente y manejo de efectivo"}], "habilidades_blandas": ["Liderazgo", "Capacidad de organizaci├│n", "Resoluci├│n de problemas", "Atenci├│n al cliente", "Habilidades sociales", "Responsabilidad en el trabajo", "Proactividad", "T├®cnicas de venta", "Capacitaci├│n de personal", "Motivaci├│n de equipos", "Planificaci├│n estrat├®gica"], "resumen_profesional": "Profesional altamente competente con m├ís de 34 a├▒os de experiencia en gesti├│n empresarial, ventas, liderazgo y operaciones. Trayectoria s├│lida en el sector bancario (23 a├▒os), log├¡stica y actualmente en mensajer├¡a. Especializado en ventas PYME, gesti├│n de equipos, optimizaci├│n de operaciones y estrategia comercial. Experiencia comprobada en incremento de ventas, liderazgo de equipos multidisciplinarios y gesti├│n de centros de distribuci├│n. Formaci├│n en Administraci├│n de Empresas con especialidad en Desarrollo Empresarial y de Negocios.", "habilidades_tecnicas": ["Ventas por Call Center", "Cash Management", "Gesti├│n de CEDIS", "Log├¡stica y distribuci├│n", "Colocaci├│n de pr├®stamos empresariales", "Contabilidad", "Operaciones bancarias", "Gesti├│n de transporte", "Consultor├¡a empresarial"], "posiciones_recomendadas": ["Gerente de Operaciones", "Gerente Comercial", "Director de Ventas PYME", "Gerente de Sucursal Bancaria", "Consultor de Negocios Senior", "Gerente de Desarrollo Empresarial", "Director de CEDIS / Centro de Distribuci├│n", "Gerente Regional de Ventas", "Gerente de Relaciones Empresariales", "Director de Operaciones Log├¡sticas"], "a├▒os_experiencia_total": 34}	2025-11-26 23:27:32.066236+00	13	7
\.


--
-- Data for Name: candidates_candidatenote; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.candidates_candidatenote (id, note, is_important, created_at, candidate_id, created_by_id) FROM stdin;
\.


--
-- Data for Name: candidates_candidateprofile; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.candidates_candidateprofile (id, status, match_percentage, overall_rating, notes, rejection_reason, applied_at, interview_date, offer_date, candidate_id, profile_id) FROM stdin;
1	applied	42	\N	Candidato agregado por carga masiva de CVs		2025-11-25 19:26:27.217608+00	\N	\N	9	2
3	applied	28	\N	Candidato agregado por carga masiva de CVs		2025-11-25 19:58:38.943182+00	\N	\N	8	2
4	applied	78	\N	Candidato agregado por carga masiva de CVs		2025-11-26 23:25:32.951492+00	\N	\N	11	2
5	applied	78	\N	Candidato agregado por carga masiva de CVs		2025-11-26 23:26:37.57545+00	\N	\N	12	2
6	applied	58	\N	Candidato agregado por carga masiva de CVs		2025-11-26 23:27:32.085132+00	\N	\N	13	2
\.


--
-- Data for Name: candidates_candidatestatushistory; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.candidates_candidatestatushistory (id, from_status, to_status, notes, "timestamp", candidate_id, changed_by_id) FROM stdin;
\.


--
-- Data for Name: clients_client; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.clients_client (id, company_name, rfc, industry, website, contact_name, contact_email, contact_phone, contact_position, address_street, address_city, address_state, address_zip, address_country, is_active, notes, created_at, updated_at, assigned_to_id, created_by_id, share_token, share_token_expires_at, share_token_created_at) FROM stdin;
2	Papas San Rafael	RFC123456789	Venta de Alimentos	http://www.papassanrafael.com	Contacto Papas	gerente@papassanrafael.com	7223334444	Gerente	Av. Ignacio Villavicencio	Metepec	Estado de México	52140	México	t	Este cliente es una representación ficticia de un cliente.	2025-11-19 17:07:57.375458+00	2025-11-19 17:07:57.375473+00	7	\N	\N	\N	\N
1	Hidrolands	RFC01010101	Venta de Agua	http://www.hidrolands.com	Contacto Hidrolands	gerente@hidrolands.com	7225556666	Gerente	Av. Ignacio Altamirano	Métepec	Estado de Méxixo	51240	México	t	Este cliente no es más que una representación de un cliente ficticio	2025-11-19 17:04:22.621914+00	2025-11-19 17:04:22.621933+00	7	\N	\N	\N	\N
\.


--
-- Data for Name: clients_contactperson; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.clients_contactperson (id, name, "position", email, phone, is_primary, notes, created_at, client_id) FROM stdin;
\.


--
-- Data for Name: clients_sharedlink; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.clients_sharedlink (id, token, created_at, expires_at, duration_hours, used_at, status, created_by_id, client_id) FROM stdin;
\.


--
-- Data for Name: django_admin_log; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_admin_log (id, action_time, object_id, object_repr, action_flag, change_message, content_type_id, user_id) FROM stdin;
1	2025-11-04 22:24:34.935368+00	2	Director Test bechapra (test.director@bechapra.com)	1	[{"added": {}}]	15	1
2	2025-11-12 18:47:19.895003+00	3	Administrador Bechapra (admin@bechapra.com)	1	[{"added": {}}]	15	1
3	2025-11-12 18:47:53.576668+00	3	Director Bechapra (director@bechapra.com)	2	[{"changed": {"fields": ["Email", "First name"]}}]	15	1
4	2025-11-12 18:48:50.231343+00	4	Director Bechapra (director01@bechapra.com)	1	[{"added": {}}]	15	1
5	2025-11-12 18:50:09.904558+00	5	Supervisor Bechapra (supervisor@bechapra.com)	1	[{"added": {}}]	15	1
6	2025-11-18 17:57:33.968518+00	6	Director Bechapra 01 (direc.bechapra@bechapra.com)	1	[{"added": {}}]	15	1
7	2025-11-19 16:29:16.843012+00	7	Director Bechapra (director@bechapra.com)	1	[{"added": {}}]	15	1
8	2025-11-19 17:04:22.625167+00	1	Hidrolands	1	[{"added": {}}]	17	1
9	2025-11-19 17:07:57.377452+00	2	Papas San Rafael	1	[{"added": {}}]	17	1
10	2025-11-19 18:11:23.080457+00	1	Contador Publico - Papas San Rafael	1	[{"added": {}}, {"added": {"name": "Documento del Perfil", "object": "PDF del Perfil - Contador Publico - Papas San Rafael"}}]	19	1
11	2025-11-25 19:24:19.52211+00	2	Gerente de Producto - Papas San Rafael	1	[{"added": {}}]	19	1
\.


--
-- Data for Name: django_celery_beat_clockedschedule; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_beat_clockedschedule (id, clocked_time) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_crontabschedule; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_beat_crontabschedule (id, minute, hour, day_of_week, day_of_month, month_of_year, timezone) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_intervalschedule; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_beat_intervalschedule (id, every, period) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_periodictask; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_beat_periodictask (id, name, task, args, kwargs, queue, exchange, routing_key, expires, enabled, last_run_at, total_run_count, date_changed, description, crontab_id, interval_id, solar_id, one_off, start_time, priority, headers, clocked_id, expire_seconds) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_periodictasks; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_beat_periodictasks (ident, last_update) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_solarschedule; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_beat_solarschedule (id, event, latitude, longitude) FROM stdin;
\.


--
-- Data for Name: django_celery_results_chordcounter; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_results_chordcounter (id, group_id, sub_tasks, count) FROM stdin;
\.


--
-- Data for Name: django_celery_results_groupresult; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_results_groupresult (id, group_id, date_created, date_done, content_type, content_encoding, result) FROM stdin;
\.


--
-- Data for Name: django_celery_results_taskresult; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_celery_results_taskresult (id, task_id, status, content_type, content_encoding, result, date_done, traceback, meta, task_args, task_kwargs, task_name, worker, date_created, periodic_task_name) FROM stdin;
\.


--
-- Data for Name: django_content_type; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_content_type (id, app_label, model) FROM stdin;
1	admin	logentry
2	auth	permission
3	auth	group
4	contenttypes	contenttype
5	sessions	session
6	django_celery_beat	crontabschedule
7	django_celery_beat	intervalschedule
8	django_celery_beat	periodictask
9	django_celery_beat	periodictasks
10	django_celery_beat	solarschedule
11	django_celery_beat	clockedschedule
12	django_celery_results	taskresult
13	django_celery_results	chordcounter
14	django_celery_results	groupresult
15	accounts	user
16	accounts	useractivity
17	clients	client
18	clients	contactperson
19	profiles	profile
20	profiles	profiledocument
21	profiles	profilestatushistory
22	candidates	candidate
23	candidates	candidatedocument
24	candidates	candidatenote
25	candidates	candidateprofile
26	candidates	candidatestatushistory
27	ai_services	aiconfiguration
28	ai_services	aiprompttemplate
29	ai_services	aianalysishistory
30	ai_services	ailog
31	ai_services	candidateprofilematching
32	ai_services	cvanalysis
33	ai_services	profilegeneration
34	evaluations	candidateevaluation
35	evaluations	evaluationcomment
36	evaluations	evaluationtemplate
37	evaluations	evaluationquestion
38	evaluations	evaluationanswer
39	notifications	notificationpreference
40	notifications	notificationtemplate
41	notifications	notification
42	notifications	emaillog
43	documents	documentsection
44	documents	documenttemplate
45	documents	generateddocument
46	documents	documentlog
47	candidates	bulkcvupload
48	clients	sharedlink
49	documents	documentsharelink
50	backups	backuplog
\.


--
-- Data for Name: django_migrations; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_migrations (id, app, name, applied) FROM stdin;
1	contenttypes	0001_initial	2025-11-04 17:54:45.958564+00
2	contenttypes	0002_remove_content_type_name	2025-11-04 17:54:45.968868+00
3	auth	0001_initial	2025-11-04 17:54:46.039384+00
4	auth	0002_alter_permission_name_max_length	2025-11-04 17:54:46.046859+00
5	auth	0003_alter_user_email_max_length	2025-11-04 17:54:46.055396+00
6	auth	0004_alter_user_username_opts	2025-11-04 17:54:46.064333+00
7	auth	0005_alter_user_last_login_null	2025-11-04 17:54:46.070942+00
8	auth	0006_require_contenttypes_0002	2025-11-04 17:54:46.073899+00
9	auth	0007_alter_validators_add_error_messages	2025-11-04 17:54:46.083147+00
10	auth	0008_alter_user_username_max_length	2025-11-04 17:54:46.090529+00
11	auth	0009_alter_user_last_name_max_length	2025-11-04 17:54:46.09863+00
12	auth	0010_alter_group_name_max_length	2025-11-04 17:54:46.108783+00
13	auth	0011_update_proxy_permissions	2025-11-04 17:54:46.117031+00
14	auth	0012_alter_user_first_name_max_length	2025-11-04 17:54:46.124483+00
15	accounts	0001_initial	2025-11-04 17:54:46.213977+00
16	admin	0001_initial	2025-11-04 17:54:46.251532+00
17	admin	0002_logentry_remove_auto_add	2025-11-04 17:54:46.261461+00
18	admin	0003_logentry_add_action_flag_choices	2025-11-04 17:54:46.273475+00
19	clients	0001_initial	2025-11-04 17:54:46.342647+00
20	profiles	0001_initial	2025-11-04 17:54:46.597342+00
21	candidates	0001_initial	2025-11-04 17:54:46.931396+00
22	ai_services	0001_initial	2025-11-04 17:54:47.339035+00
23	django_celery_beat	0001_initial	2025-11-04 17:54:47.398326+00
24	django_celery_beat	0002_auto_20161118_0346	2025-11-04 17:54:47.419729+00
25	django_celery_beat	0003_auto_20161209_0049	2025-11-04 17:54:47.438603+00
26	django_celery_beat	0004_auto_20170221_0000	2025-11-04 17:54:47.446003+00
27	django_celery_beat	0005_add_solarschedule_events_choices	2025-11-04 17:54:47.453492+00
28	django_celery_beat	0006_auto_20180322_0932	2025-11-04 17:54:47.511463+00
29	django_celery_beat	0007_auto_20180521_0826	2025-11-04 17:54:47.53868+00
30	django_celery_beat	0008_auto_20180914_1922	2025-11-04 17:54:47.598594+00
31	django_celery_beat	0006_auto_20180210_1226	2025-11-04 17:54:47.638308+00
32	django_celery_beat	0006_periodictask_priority	2025-11-04 17:54:47.657619+00
33	django_celery_beat	0009_periodictask_headers	2025-11-04 17:54:47.678408+00
34	django_celery_beat	0010_auto_20190429_0326	2025-11-04 17:54:48.140551+00
35	django_celery_beat	0011_auto_20190508_0153	2025-11-04 17:54:48.166867+00
36	django_celery_beat	0012_periodictask_expire_seconds	2025-11-04 17:54:48.181942+00
37	django_celery_beat	0013_auto_20200609_0727	2025-11-04 17:54:48.200998+00
38	django_celery_beat	0014_remove_clockedschedule_enabled	2025-11-04 17:54:48.211074+00
39	django_celery_beat	0015_edit_solarschedule_events_choices	2025-11-04 17:54:48.218427+00
40	django_celery_beat	0016_alter_crontabschedule_timezone	2025-11-04 17:54:48.237025+00
41	django_celery_beat	0017_alter_crontabschedule_month_of_year	2025-11-04 17:54:48.251311+00
42	django_celery_beat	0018_improve_crontab_helptext	2025-11-04 17:54:48.264338+00
43	django_celery_results	0001_initial	2025-11-04 17:54:48.289635+00
44	django_celery_results	0002_add_task_name_args_kwargs	2025-11-04 17:54:48.303081+00
45	django_celery_results	0003_auto_20181106_1101	2025-11-04 17:54:48.307966+00
46	django_celery_results	0004_auto_20190516_0412	2025-11-04 17:54:48.361121+00
47	django_celery_results	0005_taskresult_worker	2025-11-04 17:54:48.374381+00
48	django_celery_results	0006_taskresult_date_created	2025-11-04 17:54:48.429504+00
49	django_celery_results	0007_remove_taskresult_hidden	2025-11-04 17:54:48.43576+00
50	django_celery_results	0008_chordcounter	2025-11-04 17:54:48.458142+00
51	django_celery_results	0009_groupresult	2025-11-04 17:54:48.58373+00
52	django_celery_results	0010_remove_duplicate_indices	2025-11-04 17:54:48.592945+00
53	django_celery_results	0011_taskresult_periodic_task_name	2025-11-04 17:54:48.59983+00
54	documents	0001_initial	2025-11-04 17:54:49.321571+00
55	evaluations	0001_initial	2025-11-04 17:54:50.242835+00
56	notifications	0001_initial	2025-11-04 17:54:50.93403+00
57	sessions	0001_initial	2025-11-04 17:54:50.953818+00
58	candidates	0002_bulkcvupload	2025-11-19 21:17:54.875477+00
59	candidates	0003_alter_candidatedocument_document_type	2026-02-09 14:27:21.779418+00
60	clients	0002_client_share_token_client_share_token_expires_at	2026-02-09 14:27:22.012152+00
61	clients	0003_client_share_token_created_at	2026-02-09 14:27:22.113259+00
62	clients	0004_sharedlink	2026-02-09 14:27:22.447568+00
63	documents	0002_documentsharelink	2026-02-09 14:27:22.692888+00
64	evaluations	0002_evaluationtemplate_share_token	2026-02-09 14:27:22.81935+00
65	evaluations	0003_add_question_types	2026-02-09 14:27:22.94322+00
66	profiles	0002_profile_published_platforms	2026-02-09 14:27:23.05729+00
67	profiles	0003_profiledocument_published_platforms	2026-02-09 14:27:23.190895+00
68	profiles	0004_profile_share_token	2026-02-09 14:27:23.514312+00
69	profiles	0005_profile_share_token_expires_at	2026-02-09 14:27:23.645944+00
70	backups	0001_initial	2026-02-09 17:11:35.418338+00
\.


--
-- Data for Name: django_session; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_session (session_key, session_data, expire_date) FROM stdin;
wms428umsxi6y9rayl4fmaro693v149p	.eJxVjMsOwiAQRf-FtSHADC-X7v0GMjBEqoYmpV0Z_12bdKHbe865L5FoW1vaRl3SxOIstDj9bpnKo_Yd8J36bZZl7usyZbkr8qBDXmeuz8vh_h00Gu1bo2VC523OAYolUMyRuIDLwOSM9cFrqOiBbcAI0RVUWpkYCLMJTov3B9k-NuU:1vGPU8:riwjE6KHBTSHdLe8t2dBmVUdm6X_Coa9Q-El-ZiNJ7w	2025-11-18 22:26:40.239681+00
7891pjiwn1nv0082s7y2b8wuu71yh7su	.eJxVjMsOwiAQRf-FtSHADC-X7v0GMjBEqoYmpV0Z_12bdKHbe865L5FoW1vaRl3SxOIstDj9bpnKo_Yd8J36bZZl7usyZbkr8qBDXmeuz8vh_h00Gu1bo2VC523OAYolUMyRuIDLwOSM9cFrqOiBbcAI0RVUWpkYCLMJTov3B9k-NuU:1vNweQ:Z6QmTMEbiet5wxZXQHp9NwJC3_l1RpzWSb-QkYqNJuc	2025-12-09 17:16:26.417666+00
n0xhmzr200ceoa426j1hxc1vfbo9i3bh	.eJxVjDkOwjAURO_iGln-lheZkp4zWOMNB5AtxUkVcXcSKQUU08x7MxvzWJfq15FnPyV2ZcQuv11AfOV2gPREe3Qee1vmKfBD4Scd_N5Tft9O9--gYtR9DSKb4UoBpEYUtEckEjIHp4KmAB1lUTZbY51RspCTggjGQSWhiH2-9lk3pQ:1vpSOx:Hd9ZCHUJ_0-0VgK2Apyj02dE64jZR8SncLfhfNbfsBo	2026-02-23 14:38:11.162234+00
\.


--
-- Data for Name: documents_documentlog; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.documents_documentlog (id, action, details, ip_address, created_at, user_id, document_id) FROM stdin;
\.


--
-- Data for Name: documents_documentsection; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.documents_documentsection (id, name, code, description, content, "order", is_active, available_variables, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: documents_documentsharelink; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.documents_documentsharelink (id, token, requested_document_types, uploaded_documents, status, expires_at, message, config, created_at, updated_at, access_count, last_accessed_at, completed_at, candidate_id, created_by_id) FROM stdin;
1	b63c222d7f1eb1eb175bee200b8e9d547ea71a4416ecf68c0836a2e3ab366a17	["nss", "situacion_fiscal"]	[]	active	2026-02-16 22:21:49.742713+00	saj	{}	2026-02-09 22:21:49.743324+00	2026-02-09 22:21:49.743343+00	1	2026-02-09 22:22:01.87973+00	\N	8	7
\.


--
-- Data for Name: documents_documenttemplate; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.documents_documenttemplate (id, name, description, document_type, header_text, footer_text, logo, style_config, sections, is_active, is_default, created_at, updated_at, created_by_id) FROM stdin;
\.


--
-- Data for Name: documents_generateddocument; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.documents_generateddocument (id, title, description, custom_data, file, file_size, status, error_message, generation_time, download_count, last_downloaded_at, version, created_at, updated_at, candidate_id, generated_by_id, parent_document_id, profile_id, template_id) FROM stdin;
\.


--
-- Data for Name: evaluations_candidateevaluation; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.evaluations_candidateevaluation (id, status, assigned_at, started_at, completed_at, reviewed_at, expires_at, auto_score, manual_score, final_score, passed, evaluator_comments, internal_notes, time_taken_minutes, assigned_by_id, candidate_id, reviewed_by_id, template_id) FROM stdin;
1	pending	2025-11-26 23:14:26.817794+00	\N	\N	\N	2025-12-03 23:14:26.075+00	\N	\N	\N	\N			\N	7	8	\N	1
\.


--
-- Data for Name: evaluations_evaluationanswer; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.evaluations_evaluationanswer (id, answer_text, selected_option, scale_value, file_upload, is_correct, points_earned, feedback, answered_at, evaluation_id, question_id) FROM stdin;
\.


--
-- Data for Name: evaluations_evaluationcomment; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.evaluations_evaluationcomment (id, comment, is_internal, created_at, evaluation_id, user_id) FROM stdin;
\.


--
-- Data for Name: evaluations_evaluationquestion; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.evaluations_evaluationquestion (id, question_text, question_type, options, correct_answer, points, is_required, "order", help_text, created_at, updated_at, template_id) FROM stdin;
\.


--
-- Data for Name: evaluations_evaluationtemplate; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.evaluations_evaluationtemplate (id, title, description, category, duration_minutes, passing_score, is_active, is_template, created_at, updated_at, created_by_id, profile_id, share_token) FROM stdin;
2	Evaluación - Contadores (Copia)	Prueba de plantiñllas de avaluación	technical	60	85.00	f	t	2025-11-25 18:03:51.559677+00	2025-11-25 18:03:51.559696+00	7	\N	\N
3	Evaluación - Contadores (Copia)	Prueba de plantiñllas de avaluación	technical	60	85.00	t	t	2025-11-25 18:03:52.444388+00	2026-02-11 01:02:03.178714+00	7	\N	\N
1	Evaluación - Contadores	Prueba de plantiñllas de avaluación	technical	60	85.00	t	t	2025-11-24 19:57:21.186028+00	2026-02-11 01:02:07.606517+00	7	\N	c337e983-8145-441c-a6a3-72ffe91fb5ea
\.


--
-- Data for Name: notifications_emaillog; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.notifications_emaillog (id, recipient, subject, body_text, body_html, status, sent_at, error_message, opened_at, clicked_at, created_at, headers, attachments, notification_id) FROM stdin;
1	admin@bausen.com		Por favor, visualiza este correo en formato HTML.	<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Reporte Semanal del Sistema - PReclutamiento</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:bausen_logo" alt="PReclutamiento" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                        </td>\n                    </tr>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">Admin Bausen</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Este es tu resumen semanal con las estadísticas más importantes del sistema de reclutamiento correspondiente al periodo del <strong style="font-weight: 600;">02 de February, 2026</strong> al <strong style="font-weight: 600;">09 de February, 2026</strong>.\n                            </p>\n                            \n                            <!-- Resumen Ejecutivo -->\n                            <table width="100%" cellpadding="25" cellspacing="0" border="0" style="background: linear-gradient(135deg, #E8F4FF 0%, #D1E7FF 100%); border-left: 4px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h2 style="color: #0052CC; font-size: 20px; font-weight: 600; margin: 0 0 20px 0;">Resumen Ejecutivo</h2>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">2</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Activos:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">1</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Candidatos Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">6</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #0052CC;">Coincidencia Promedio:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">0%</td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Actividad de la Semana -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Actividad de la Semana</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        <table width="100%" cellpadding="10" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Perfiles:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E3F2FD; color: #1565C0; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Perfiles Completados:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #2E7D32; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Candidatos:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #EDE7F6; color: #5E35B1; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Entrevistas Realizadas:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #FFF8E1; color: #F57C00; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600;">Contrataciones:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #1B5E20; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Distribución por Estado -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Perfiles por Estado</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="margin: 10px 0 0 0; background-color: #ffffff; border-left: 3px solid #0052CC;">\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600; font-size: 14px;">Pendiente de Aprobación</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 14px;">1</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="margin: 10px 0 0 0; background-color: #ffffff; border-left: 3px solid #0052CC;">\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600; font-size: 14px;">Aprobado</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 14px;">1</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        \n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Top 5 Perfiles -->\n                            \n                            \n                            <!-- Success Message -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #E8F5E9; border-left: 4px solid #4CAF50; margin: 30px 0 0 0;">\n                                <tr>\n                                    <td style="text-align: center;">\n                                        <p style="color: #333333; margin: 0; font-size: 15px; font-weight: 600;">Excelente trabajo esta semana</p>\n                                        <p style="color: #555555; margin: 10px 0 0 0; font-size: 14px;">\n                                            El sistema continúa operando de manera eficiente.<br>\n                                            Sigue monitoreando el progreso de los perfiles activos.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0 0 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="http://localhost:3000/director/" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Ir al Dashboard</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 13px; color: #999999; text-align: center; line-height: 1.6; margin: 20px 0 0 0;">\n                                Este reporte se genera automáticamente cada lunes a las 9:00 AM.<br>\n                                Para ver estadísticas en tiempo real, visita el dashboard del sistema.\n                            </p>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <h3 style="font-size: 28px; font-weight: 700; color: #ffffff; margin: 0 0 15px 0;">\n                                <img src="cid:bausen_logo" alt="PReclutamiento" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </h3>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="http://localhost:3000" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:soporte@tudominio.com" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © 2026 PReclutamiento. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>	sent	2026-02-09 15:00:03.372349+00		\N	\N	2026-02-09 15:00:03.378714+00	{}	[]	\N
2	director@bausen.com		Por favor, visualiza este correo en formato HTML.	<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Reporte Semanal del Sistema - PReclutamiento</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:bausen_logo" alt="PReclutamiento" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                        </td>\n                    </tr>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">Director Bechapra</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Este es tu resumen semanal con las estadísticas más importantes del sistema de reclutamiento correspondiente al periodo del <strong style="font-weight: 600;">02 de February, 2026</strong> al <strong style="font-weight: 600;">09 de February, 2026</strong>.\n                            </p>\n                            \n                            <!-- Resumen Ejecutivo -->\n                            <table width="100%" cellpadding="25" cellspacing="0" border="0" style="background: linear-gradient(135deg, #E8F4FF 0%, #D1E7FF 100%); border-left: 4px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h2 style="color: #0052CC; font-size: 20px; font-weight: 600; margin: 0 0 20px 0;">Resumen Ejecutivo</h2>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">2</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Activos:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">1</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Candidatos Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">6</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #0052CC;">Coincidencia Promedio:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">0%</td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Actividad de la Semana -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Actividad de la Semana</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        <table width="100%" cellpadding="10" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Perfiles:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E3F2FD; color: #1565C0; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Perfiles Completados:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #2E7D32; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Candidatos:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #EDE7F6; color: #5E35B1; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Entrevistas Realizadas:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #FFF8E1; color: #F57C00; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600;">Contrataciones:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #1B5E20; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Distribución por Estado -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Perfiles por Estado</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="margin: 10px 0 0 0; background-color: #ffffff; border-left: 3px solid #0052CC;">\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600; font-size: 14px;">Pendiente de Aprobación</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 14px;">1</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="margin: 10px 0 0 0; background-color: #ffffff; border-left: 3px solid #0052CC;">\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600; font-size: 14px;">Aprobado</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 14px;">1</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        \n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Top 5 Perfiles -->\n                            \n                            \n                            <!-- Success Message -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #E8F5E9; border-left: 4px solid #4CAF50; margin: 30px 0 0 0;">\n                                <tr>\n                                    <td style="text-align: center;">\n                                        <p style="color: #333333; margin: 0; font-size: 15px; font-weight: 600;">Excelente trabajo esta semana</p>\n                                        <p style="color: #555555; margin: 10px 0 0 0; font-size: 14px;">\n                                            El sistema continúa operando de manera eficiente.<br>\n                                            Sigue monitoreando el progreso de los perfiles activos.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0 0 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="http://localhost:3000/director/" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Ir al Dashboard</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 13px; color: #999999; text-align: center; line-height: 1.6; margin: 20px 0 0 0;">\n                                Este reporte se genera automáticamente cada lunes a las 9:00 AM.<br>\n                                Para ver estadísticas en tiempo real, visita el dashboard del sistema.\n                            </p>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <h3 style="font-size: 28px; font-weight: 700; color: #ffffff; margin: 0 0 15px 0;">\n                                <img src="cid:bausen_logo" alt="PReclutamiento" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </h3>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="http://localhost:3000" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:soporte@tudominio.com" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © 2026 PReclutamiento. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>	sent	2026-02-09 15:00:03.398951+00		\N	\N	2026-02-09 15:00:03.402516+00	{}	[]	\N
3	jpedroza.bechapra@gmail.com		Por favor, visualiza este correo en formato HTML.	<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Reporte Semanal del Sistema - PReclutamiento</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:bausen_logo" alt="PReclutamiento" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                        </td>\n                    </tr>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">Eduardo Pedroza</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Este es tu resumen semanal con las estadísticas más importantes del sistema de reclutamiento correspondiente al periodo del <strong style="font-weight: 600;">02 de February, 2026</strong> al <strong style="font-weight: 600;">09 de February, 2026</strong>.\n                            </p>\n                            \n                            <!-- Resumen Ejecutivo -->\n                            <table width="100%" cellpadding="25" cellspacing="0" border="0" style="background: linear-gradient(135deg, #E8F4FF 0%, #D1E7FF 100%); border-left: 4px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h2 style="color: #0052CC; font-size: 20px; font-weight: 600; margin: 0 0 20px 0;">Resumen Ejecutivo</h2>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">2</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Activos:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">1</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Candidatos Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">6</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #0052CC;">Coincidencia Promedio:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">0%</td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Actividad de la Semana -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Actividad de la Semana</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        <table width="100%" cellpadding="10" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Perfiles:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E3F2FD; color: #1565C0; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Perfiles Completados:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #2E7D32; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Candidatos:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #EDE7F6; color: #5E35B1; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Entrevistas Realizadas:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #FFF8E1; color: #F57C00; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600;">Contrataciones:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #1B5E20; padding: 6px 14px; border-radius: 12px; font-weight: 600;">0</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Distribución por Estado -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Perfiles por Estado</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="margin: 10px 0 0 0; background-color: #ffffff; border-left: 3px solid #0052CC;">\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600; font-size: 14px;">Pendiente de Aprobación</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 14px;">1</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="margin: 10px 0 0 0; background-color: #ffffff; border-left: 3px solid #0052CC;">\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600; font-size: 14px;">Aprobado</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 14px;">1</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        \n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Top 5 Perfiles -->\n                            \n                            \n                            <!-- Success Message -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #E8F5E9; border-left: 4px solid #4CAF50; margin: 30px 0 0 0;">\n                                <tr>\n                                    <td style="text-align: center;">\n                                        <p style="color: #333333; margin: 0; font-size: 15px; font-weight: 600;">Excelente trabajo esta semana</p>\n                                        <p style="color: #555555; margin: 10px 0 0 0; font-size: 14px;">\n                                            El sistema continúa operando de manera eficiente.<br>\n                                            Sigue monitoreando el progreso de los perfiles activos.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0 0 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="http://localhost:3000/director/" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Ir al Dashboard</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 13px; color: #999999; text-align: center; line-height: 1.6; margin: 20px 0 0 0;">\n                                Este reporte se genera automáticamente cada lunes a las 9:00 AM.<br>\n                                Para ver estadísticas en tiempo real, visita el dashboard del sistema.\n                            </p>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <h3 style="font-size: 28px; font-weight: 700; color: #ffffff; margin: 0 0 15px 0;">\n                                <img src="cid:bausen_logo" alt="PReclutamiento" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </h3>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="http://localhost:3000" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:soporte@tudominio.com" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © 2026 PReclutamiento. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>	sent	2026-02-09 15:00:03.407591+00		\N	\N	2026-02-09 15:00:03.419646+00	{}	[]	\N
\.


--
-- Data for Name: notifications_notification; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.notifications_notification (id, title, message, email_subject, email_body, status, notification_type, priority, object_id, context_data, created_at, sent_at, read_at, expires_at, email_sent, email_error, action_url, content_type_id, recipient_id, template_id) FROM stdin;
\.


--
-- Data for Name: notifications_notificationpreference; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.notifications_notificationpreference (id, email_notifications_enabled, in_app_notifications_enabled, notify_evaluations, notify_candidates, notify_profiles, notify_system, notify_reminders, notify_alerts, digest_enabled, digest_time, sound_enabled, desktop_notifications, created_at, updated_at, user_id) FROM stdin;
\.


--
-- Data for Name: notifications_notificationtemplate; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.notifications_notificationtemplate (id, name, title, description, category, notification_type, email_subject, email_body_html, email_body_text, in_app_title, in_app_message, is_active, priority, available_variables, created_at, updated_at, created_by_id) FROM stdin;
1	base_email	Base Email	Plantilla sincronizada desde archivo base_email.html	system	email		<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>{% block title %}{{ site_name }}{% endblock %}</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1); max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="font-size: 32px; font-weight: 700; color: #0052CC; letter-spacing: -0.5px;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                            </div>\n                            <div style="font-size: 14px; color: #666666; margin-top: 5px;">\n                                Sistema de Gestión de Reclutamiento\n                            </div>\n                        </td>\n                    </tr>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px 40px 30px 40px; background-color: #ffffff;">\n                            {% block content %}\n                            <!-- Contenido específico de cada email -->\n                            {% endblock %}\n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center; color: #ffffff;">\n                            <div style="font-size: 28px; font-weight: 700; color: #ffffff; margin-bottom: 15px;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </div>\n                            \n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0; line-height: 1.5;">\n                                Si tienes alguna pregunta, no dudes en contactarnos.\n                            </p>\n                            \n                            <div style="margin: 15px 0;">\n                                <a href="{{ site_url }}" style="color: #ffffff; text-decoration: none; margin: 0 10px; font-size: 13px; border-bottom: 1px solid transparent;">Portal Web</a>\n                                <span style="color: #ffffff; margin: 0 5px;">•</span>\n                                <a href="mailto:{{ support_email }}" style="color: #ffffff; text-decoration: none; margin: 0 10px; font-size: 13px; border-bottom: 1px solid transparent;">Soporte</a>\n                            </div>\n                            \n                            <p style="font-size: 12px; color: #B3D4FF; margin-top: 15px;">\n                                Copyright © {{ year }} {{ site_name }}. Todos los derechos reservados.\n                            </p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="margin-top: 20px; max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center; padding: 0 20px;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>				t	normal	[]	2026-02-09 08:36:41.211313+00	2026-02-09 08:36:41.211347+00	\N
2	client_deadline_reminder	Client Deadline Reminder	Plantilla sincronizada desde archivo client_deadline_reminder.html	system	email		<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Recordatorio de Fecha Límite - {{ site_name }}</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                        </td>\n                    </tr>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">{{ contact_name }}</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Te escribimos para recordarte que la fecha límite del perfil de reclutamiento para <strong style="font-weight: 600;">{{ position_title }}</strong> se aproxima.\n                            </p>\n                            \n                            <!-- Deadline Warning Box -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #FFF8E1; border-left: 4px solid #FFC107; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="text-align: center;">\n                                        <p style="color: #333333; font-size: 14px; margin: 0 0 10px 0;">Fecha Límite</p>\n                                        <p style="color: #000000; font-size: 22px; font-weight: 700; margin: 0;">{{ deadline }}</p>\n                                        <p style="color: #FF6B00; font-size: 16px; font-weight: 600; margin: 10px 0 0 0;">Quedan {{ days_remaining }} días</p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Status Info Box -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #E8F4FF; border-left: 4px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h2 style="font-size: 18px; font-weight: 600; color: #0052CC; margin: 0 0 15px 0;">Estado Actual del Proceso</h2>\n                                        \n                                        <table width="100%" cellpadding="5" cellspacing="0" border="0">\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px; width: 50%;">Total de Candidatos:</td>\n                                                <td style="color: #555555; font-size: 14px;">{{ total_candidates }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px;">Candidatos Entrevistados:</td>\n                                                <td style="color: #555555; font-size: 14px;">{{ interviewed_candidates }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px;">Supervisor Asignado:</td>\n                                                <td style="color: #555555; font-size: 14px;">{{ supervisor_name }}</td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 20px 0;">\n                                Nuestro equipo continúa trabajando activamente para completar el proceso dentro del plazo establecido. Si necesitas:\n                            </p>\n                            \n                            <table width="100%" cellpadding="0" cellspacing="0" border="0">\n                                <tr>\n                                    <td style="padding: 0 0 0 20px;">\n                                        <p style="color: #333333; font-size: 15px; line-height: 1.8; margin: 5px 0;"><strong style="font-weight: 600;">• Extender la fecha límite:</strong> Contáctanos lo antes posible para ajustar el cronograma</p>\n                                        <p style="color: #333333; font-size: 15px; line-height: 1.8; margin: 5px 0;"><strong style="font-weight: 600;">• Acelerar el proceso:</strong> Podemos priorizar las entrevistas pendientes</p>\n                                        <p style="color: #333333; font-size: 15px; line-height: 1.8; margin: 5px 0;"><strong style="font-weight: 600;">• Revisar candidatos:</strong> Hay perfiles disponibles para tu evaluación</p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0 0 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="{{ profile_url }}" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Revisar Progreso del Perfil</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Recommendation Box -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #E8F5E9; border-left: 3px solid #4CAF50; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <p style="font-size: 14px; color: #333333; margin: 0;">\n                                            <strong style="font-weight: 600;">Recomendación:</strong> Es un buen momento para revisar los candidatos que hemos identificado y programar entrevistas para los próximos días.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 14px; color: #666666; text-align: center; line-height: 1.6; margin: 20px 0 0 0;">\n                                Si tienes alguna pregunta o necesitas ajustar la fecha límite,<br>\n                                por favor contacta a <strong style="font-weight: 600;">{{ supervisor_name }}</strong> lo antes posible.\n                            </p>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <h3 style="font-size: 28px; font-weight: 700; color: #ffffff; margin: 0 0 15px 0;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </h3>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="{{ site_url }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:{{ support_email }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © {{ year }} {{ site_name }}. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>				t	normal	[]	2026-02-09 08:36:41.268058+00	2026-02-09 08:36:41.268091+00	\N
3	client_profile_created	Client Profile Created	Plantilla sincronizada desde archivo client_profile_created.html	system	email		<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Nuevo Perfil Creado - {{ site_name }}</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">{{ contact_name }}</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Nos complace informarte que hemos creado exitosamente el perfil de reclutamiento para <strong style="font-weight: 600;">{{ client_name }}</strong>.\n                            </p>\n                            \n                            <!-- Info Box -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #E8F4FF; border-left: 4px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h2 style="font-size: 18px; font-weight: 600; color: #0052CC; margin: 0 0 15px 0;">{{ position_title }}</h2>\n                                        \n                                        <table width="100%" cellpadding="5" cellspacing="0" border="0">\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px; width: 40%;">ID del Perfil:</td>\n                                                <td style="color: #555555; font-size: 14px;">#{{ profile_id }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px;">Fecha de Creación:</td>\n                                                <td style="color: #555555; font-size: 14px;">{{ created_date }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px;">Supervisor Asignado:</td>\n                                                <td style="color: #555555; font-size: 14px;">{{ supervisor_name }}</td>\n                                            </tr>\n                                            {% if department %}\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px;">Departamento:</td>\n                                                <td style="color: #555555; font-size: 14px;">{{ department }}</td>\n                                            </tr>\n                                            {% endif %}\n                                            {% if location %}\n                                            <tr>\n                                                <td style="font-weight: 600; color: #333333; font-size: 14px;">Ubicación:</td>\n                                                <td style="color: #555555; font-size: 14px;">{{ location }}</td>\n                                            </tr>\n                                            {% endif %}\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 20px 0;">\n                                Estamos iniciando el proceso de búsqueda de candidatos ideales para esta posición. Nuestro equipo se encargará de:\n                            </p>\n                            \n                            <table width="100%" cellpadding="0" cellspacing="0" border="0">\n                                <tr>\n                                    <td style="padding: 0 0 0 20px;">\n                                        <p style="color: #333333; font-size: 15px; line-height: 1.8; margin: 5px 0;">• Publicar la vacante en nuestras plataformas especializadas</p>\n                                        <p style="color: #333333; font-size: 15px; line-height: 1.8; margin: 5px 0;">• Realizar búsqueda activa de candidatos calificados</p>\n                                        <p style="color: #333333; font-size: 15px; line-height: 1.8; margin: 5px 0;">• Evaluar y filtrar aplicaciones mediante inteligencia artificial</p>\n                                        <p style="color: #333333; font-size: 15px; line-height: 1.8; margin: 5px 0;">• Coordinar entrevistas con los mejores candidatos</p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 20px 0;">\n                                Te mantendremos informado sobre el progreso y te enviaremos actualizaciones periódicas con los candidatos que mejor se ajusten al perfil.\n                            </p>\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="{{ profile_url }}" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Ver Detalles del Perfil</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Alert Box -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #FFF8E1; border-left: 4px solid #FFC107; margin: 20px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <p style="font-size: 14px; color: #333333; margin: 0;">\n                                            <strong style="font-weight: 600;">Próximos Pasos:</strong> Recibirás un resumen semanal con los nuevos candidatos que se postulen o sean identificados para esta posición.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <div style="font-size: 28px; font-weight: 700; color: #ffffff; margin-bottom: 15px;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </div>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="{{ site_url }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:{{ support_email }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © {{ year }} {{ site_name }}. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>				t	normal	[]	2026-02-09 08:36:41.323652+00	2026-02-09 08:36:41.323685+00	\N
4	client_profile_status_changed	Client Profile Status Changed	Plantilla sincronizada desde archivo client_profile_status_changed.html	system	email		<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Actualización del Perfil - {{ site_name }}</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">{{ contact_name }}</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Te informamos que el estado del perfil de reclutamiento para <strong style="font-weight: 600;">{{ position_title }}</strong> ha sido actualizado.\n                            </p>\n                            \n                            <!-- Status Change Box -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #E8F4FF; border-left: 4px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h2 style="font-size: 18px; font-weight: 600; color: #0052CC; margin: 0 0 20px 0;">Cambio de Estado</h2>\n                                        \n                                        <table width="100%" cellpadding="0" cellspacing="0" border="0">\n                                            <tr>\n                                                <td align="center" style="padding: 10px 0;">\n                                                    <span style="display: inline-block; background-color: #E0E0E0; color: #666666; padding: 8px 16px; border-radius: 4px; font-weight: 600; font-size: 14px;">{{ old_status_display }}</span>\n                                                    <span style="margin: 0 15px; font-size: 24px; color: #0052CC;">→</span>\n                                                    <span style="display: inline-block; background-color: #0052CC; color: #ffffff; padding: 8px 16px; border-radius: 4px; font-weight: 600; font-size: 14px;">{{ new_status_display }}</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Message Box -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #FFF8E1; border-left: 4px solid #FFC107; margin: 20px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <p style="font-size: 14px; color: #333333; margin: 0;">\n                                            <strong style="font-weight: 600;">{{ status_message }}</strong>\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            {% if notes %}\n                            <!-- Notes Box -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; border-left: 3px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <p style="font-weight: 600; color: #333333; margin: 0 0 10px 0; font-size: 14px;">Nota del equipo:</p>\n                                        <p style="color: #555555; line-height: 1.6; margin: 0; font-size: 14px;">{{ notes }}</p>\n                                    </td>\n                                </tr>\n                            </table>\n                            {% endif %}\n                            \n                            <p style="font-size: 14px; color: #666666; margin: 25px 0;">\n                                <strong style="font-weight: 600;">Fecha de actualización:</strong> {{ updated_date }}\n                            </p>\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="{{ profile_url }}" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Ver Detalles del Perfil</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 14px; color: #666666; text-align: center; line-height: 1.6; margin: 0;">\n                                Si tienes alguna pregunta sobre este cambio o necesitas más información,<br>\n                                no dudes en contactar a tu supervisor asignado.\n                            </p>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <h3 style="font-size: 28px; font-weight: 700; color: #ffffff; margin: 0 0 15px 0;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </h3>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="{{ site_url }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:{{ support_email }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © {{ year }} {{ site_name }}. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>				t	normal	[]	2026-02-09 08:36:41.386068+00	2026-02-09 08:36:41.386096+00	\N
5	client_weekly_candidates_digest	Client Weekly Candidates Digest	Plantilla sincronizada desde archivo client_weekly_candidates_digest.html	system	email		<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Resumen Semanal de Candidatos - {{ site_name }}</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                        </td>\n                    </tr>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">{{ contact_name }}</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Durante la semana del <strong style="font-weight: 600;">{{ week_start }}</strong> al <strong style="font-weight: 600;">{{ week_end }}</strong>, hemos agregado <strong style="font-weight: 600;">{{ candidates_count }} nuevo(s) candidato(s)</strong> al perfil de <strong style="font-weight: 600;">{{ position_title }}</strong>.\n                            </p>\n                            \n                            <!-- Alert Info -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #FFF8E1; border-left: 4px solid #FFC107; margin: 20px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <p style="font-size: 14px; color: #333333; margin: 0;">\n                                            <strong style="font-weight: 600;">Resumen Rápido:</strong> A continuación encontrarás los candidatos con mejor coincidencia para tu posición.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Lista de Candidatos -->\n                            {% for candidate in candidates %}\n                            \n                            {% if candidate.match_percentage >= 70 %}\n                            <!-- Candidato con match >= 70% (Verde) -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; border-left: 4px solid #28a745; margin: 20px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h3 style="color: #333333; margin: 0 0 15px 0; font-size: 18px; font-weight: 600;">{{ candidate.name }}</h3>\n                                        \n                                        <table width="100%" cellpadding="5" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr>\n                                                <td style="width: 40%; color: #666666; font-weight: 600;">Posición Actual:</td>\n                                                <td style="color: #333333;">{{ candidate.position }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Empresa:</td>\n                                                <td style="color: #333333;">{{ candidate.company }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Experiencia:</td>\n                                                <td style="color: #333333;">{{ candidate.years_experience }} año(s)</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Educación:</td>\n                                                <td style="color: #333333;">{{ candidate.education_level }}</td>\n                                            </tr>\n                                        </table>\n                                        \n                                        <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 15px 0 0 0; padding: 15px 0 0 0; border-top: 1px solid #e0e0e0;">\n                                            <tr>\n                                                <td>\n                                                    <span style="background-color: #d4edda; color: #155724; padding: 6px 12px; border-radius: 4px; font-size: 13px; font-weight: 600; margin-right: 10px;">Coincidencia: {{ candidate.match_percentage }}%</span>\n                                                    <span style="background-color: #e7f3ff; color: #0052CC; padding: 6px 12px; border-radius: 4px; font-size: 13px; font-weight: 600;">{{ candidate.status_display }}</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            {% elif candidate.match_percentage >= 50 %}\n                            <!-- Candidato con match >= 50% (Amarillo) -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; border-left: 4px solid #FFC107; margin: 20px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h3 style="color: #333333; margin: 0 0 15px 0; font-size: 18px; font-weight: 600;">{{ candidate.name }}</h3>\n                                        \n                                        <table width="100%" cellpadding="5" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr>\n                                                <td style="width: 40%; color: #666666; font-weight: 600;">Posición Actual:</td>\n                                                <td style="color: #333333;">{{ candidate.position }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Empresa:</td>\n                                                <td style="color: #333333;">{{ candidate.company }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Experiencia:</td>\n                                                <td style="color: #333333;">{{ candidate.years_experience }} año(s)</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Educación:</td>\n                                                <td style="color: #333333;">{{ candidate.education_level }}</td>\n                                            </tr>\n                                        </table>\n                                        \n                                        <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 15px 0 0 0; padding: 15px 0 0 0; border-top: 1px solid #e0e0e0;">\n                                            <tr>\n                                                <td>\n                                                    <span style="background-color: #fff3cd; color: #856404; padding: 6px 12px; border-radius: 4px; font-size: 13px; font-weight: 600; margin-right: 10px;">Coincidencia: {{ candidate.match_percentage }}%</span>\n                                                    <span style="background-color: #e7f3ff; color: #0052CC; padding: 6px 12px; border-radius: 4px; font-size: 13px; font-weight: 600;">{{ candidate.status_display }}</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            {% else %}\n                            <!-- Candidato con match < 50% (Gris) -->\n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; border-left: 4px solid #6c757d; margin: 20px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h3 style="color: #333333; margin: 0 0 15px 0; font-size: 18px; font-weight: 600;">{{ candidate.name }}</h3>\n                                        \n                                        <table width="100%" cellpadding="5" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr>\n                                                <td style="width: 40%; color: #666666; font-weight: 600;">Posición Actual:</td>\n                                                <td style="color: #333333;">{{ candidate.position }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Empresa:</td>\n                                                <td style="color: #333333;">{{ candidate.company }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Experiencia:</td>\n                                                <td style="color: #333333;">{{ candidate.years_experience }} año(s)</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #666666; font-weight: 600;">Educación:</td>\n                                                <td style="color: #333333;">{{ candidate.education_level }}</td>\n                                            </tr>\n                                        </table>\n                                        \n                                        <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 15px 0 0 0; padding: 15px 0 0 0; border-top: 1px solid #e0e0e0;">\n                                            <tr>\n                                                <td>\n                                                    <span style="background-color: #e2e3e5; color: #383d41; padding: 6px 12px; border-radius: 4px; font-size: 13px; font-weight: 600; margin-right: 10px;">Coincidencia: {{ candidate.match_percentage }}%</span>\n                                                    <span style="background-color: #e7f3ff; color: #0052CC; padding: 6px 12px; border-radius: 4px; font-size: 13px; font-weight: 600;">{{ candidate.status_display }}</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            {% endif %}\n                            \n                            {% endfor %}\n                            \n                            {% if has_more %}\n                            <!-- More Candidates Alert -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #FFF8E1; border-left: 4px solid #FFC107; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <p style="font-size: 14px; color: #333333; margin: 0;">\n                                            <strong style="font-weight: 600;">Hay más candidatos disponibles.</strong> Estos son solo algunos candidatos con mejor coincidencia. Revisa el perfil completo para ver todos.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            {% endif %}\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0 0 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="{{ profile_url }}" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Ver Todos los Candidatos</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 13px; color: #666666; text-align: center; line-height: 1.6; margin: 20px 0 0 0;">\n                                Este es un resumen automático que recibes cada semana mientras el perfil esté activo.<br>\n                                Nuestro equipo continúa trabajando para encontrar los mejores candidatos para tu posición.\n                            </p>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <h3 style="font-size: 28px; font-weight: 700; color: #ffffff; margin: 0 0 15px 0;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </h3>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="{{ site_url }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:{{ support_email }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © {{ year }} {{ site_name }}. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>				t	normal	[]	2026-02-09 08:36:41.441947+00	2026-02-09 08:36:41.44197+00	\N
6	weekly_general_report	Weekly General Report	Plantilla sincronizada desde archivo weekly_general_report.html	system	email		<!DOCTYPE html>\n<html lang="es">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>Reporte Semanal del Sistema - {{ site_name }}</title>\n</head>\n<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f5f5f5;">\n    \n    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 40px 20px;">\n        <tr>\n            <td align="center">\n                \n                <!-- Container Principal -->\n                <table width="600" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 600px;">\n                    \n                    <!-- Header -->\n                    <tr>\n                        <td style="background-color: #ffffff; padding: 30px 40px; text-align: center; border-bottom: 1px solid #e5e5e5;">\n                            <div style="text-align: center;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 260px; height: auto; display: block; margin: 0 auto;" />\n                                <p style="font-size: 14px; color: #666666; margin: 5px 0 0 0;">Sistema de Gestión de Reclutamiento</p>\n                            </div>\n                        </td>\n                    </tr>\n                    \n                    <!-- Content -->\n                    <tr>\n                        <td style="padding: 40px;">\n                            \n                            <p style="font-size: 16px; color: #333333; margin: 0 0 20px 0;">\n                                Hola <strong style="font-weight: 600; color: #000000;">{{ user_name }}</strong>,\n                            </p>\n                            \n                            <p style="font-size: 15px; color: #333333; line-height: 1.7; margin: 0 0 20px 0;">\n                                Este es tu resumen semanal con las estadísticas más importantes del sistema de reclutamiento correspondiente al periodo del <strong style="font-weight: 600;">{{ week_start }}</strong> al <strong style="font-weight: 600;">{{ week_end }}</strong>.\n                            </p>\n                            \n                            <!-- Resumen Ejecutivo -->\n                            <table width="100%" cellpadding="25" cellspacing="0" border="0" style="background: linear-gradient(135deg, #E8F4FF 0%, #D1E7FF 100%); border-left: 4px solid #0052CC; margin: 25px 0 0 0;">\n                                <tr>\n                                    <td>\n                                        <h2 style="color: #0052CC; font-size: 20px; font-weight: 600; margin: 0 0 20px 0;">Resumen Ejecutivo</h2>\n                                        \n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">{{ total_profiles }}</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Perfiles Activos:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">{{ active_profiles }}</td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #B3D9FF;">\n                                                <td style="font-weight: 600; color: #0052CC;">Candidatos Totales:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">{{ total_candidates }}</td>\n                                            </tr>\n                                            <tr>\n                                                <td style="font-weight: 600; color: #0052CC;">Coincidencia Promedio:</td>\n                                                <td style="text-align: right; color: #0052CC; font-size: 20px; font-weight: 700;">{{ avg_matching }}%</td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Actividad de la Semana -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Actividad de la Semana</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        <table width="100%" cellpadding="10" cellspacing="0" border="0" style="font-size: 14px;">\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Perfiles:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E3F2FD; color: #1565C0; padding: 6px 14px; border-radius: 12px; font-weight: 600;">{{ new_profiles_this_week }}</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Perfiles Completados:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #2E7D32; padding: 6px 14px; border-radius: 12px; font-weight: 600;">{{ completed_this_week }}</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Nuevos Candidatos:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #EDE7F6; color: #5E35B1; padding: 6px 14px; border-radius: 12px; font-weight: 600;">{{ new_candidates_this_week }}</span>\n                                                </td>\n                                            </tr>\n                                            <tr style="border-bottom: 1px solid #e0e0e0;">\n                                                <td style="color: #333333; font-weight: 600;">Entrevistas Realizadas:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #FFF8E1; color: #F57C00; padding: 6px 14px; border-radius: 12px; font-weight: 600;">{{ interviewed_this_week }}</span>\n                                                </td>\n                                            </tr>\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600;">Contrataciones:</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #E8F5E9; color: #1B5E20; padding: 6px 14px; border-radius: 12px; font-weight: 600;">{{ hired_this_week }}</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Distribución por Estado -->\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Perfiles por Estado</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #f8f9fa; margin: 0;">\n                                <tr>\n                                    <td>\n                                        {% for profile_status in profiles_by_status %}\n                                        <table width="100%" cellpadding="12" cellspacing="0" border="0" style="margin: 10px 0 0 0; background-color: #ffffff; border-left: 3px solid #0052CC;">\n                                            <tr>\n                                                <td style="color: #333333; font-weight: 600; font-size: 14px;">{{ profile_status.status }}</td>\n                                                <td style="text-align: right;">\n                                                    <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-weight: 600; font-size: 14px;">{{ profile_status.count }}</span>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        {% endfor %}\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Top 5 Perfiles -->\n                            {% if top_profiles %}\n                            <h3 style="color: #333333; font-size: 18px; font-weight: 600; margin: 30px 0 15px 0;">Top 5 Perfiles Más Activos</h3>\n                            \n                            <table width="100%" cellpadding="20" cellspacing="0" border="0" style="background-color: #FFF8E1; border-left: 4px solid #FFC107; margin: 0;">\n                                <tr>\n                                    <td>\n                                        {% for profile in top_profiles %}\n                                        <table width="100%" cellpadding="15" cellspacing="0" border="0" style="margin: 12px 0 0 0; background-color: #ffffff;">\n                                            <tr>\n                                                <td>\n                                                    <p style="margin: 0 0 8px 0;"><strong style="color: #333333; font-size: 16px;">{{ profile.position_title }}</strong></p>\n                                                    <p style="color: #666666; font-size: 13px; margin: 0 0 10px 0;">{{ profile.client_name }}</p>\n                                                    <p style="margin: 0;">\n                                                        <span style="background-color: #E3F2FD; color: #1565C0; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; margin-right: 8px;">{{ profile.candidates_count }} candidatos</span>\n                                                        <span style="background-color: #e0e0e0; color: #333333; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600;">{{ profile.status_display }}</span>\n                                                    </p>\n                                                </td>\n                                            </tr>\n                                        </table>\n                                        {% endfor %}\n                                    </td>\n                                </tr>\n                            </table>\n                            {% endif %}\n                            \n                            <!-- Success Message -->\n                            <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background-color: #E8F5E9; border-left: 4px solid #4CAF50; margin: 30px 0 0 0;">\n                                <tr>\n                                    <td style="text-align: center;">\n                                        <p style="color: #333333; margin: 0; font-size: 15px; font-weight: 600;">Excelente trabajo esta semana</p>\n                                        <p style="color: #555555; margin: 10px 0 0 0; font-size: 14px;">\n                                            El sistema continúa operando de manera eficiente.<br>\n                                            Sigue monitoreando el progreso de los perfiles activos.\n                                        </p>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Button -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 30px 0 0 0;">\n                                <tr>\n                                    <td align="center">\n                                        <a href="{{ dashboard_url }}" style="display: inline-block; background-color: #0052CC; color: #ffffff; text-decoration: none; padding: 14px 40px; border-radius: 6px; font-size: 16px; font-weight: 600;">Ir al Dashboard</a>\n                                    </td>\n                                </tr>\n                            </table>\n                            \n                            <!-- Divider -->\n                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 25px 0 0 0;">\n                                <tr>\n                                    <td style="height: 1px; background-color: #e5e5e5;"></td>\n                                </tr>\n                            </table>\n                            \n                            <p style="font-size: 13px; color: #999999; text-align: center; line-height: 1.6; margin: 20px 0 0 0;">\n                                Este reporte se genera automáticamente cada lunes a las 9:00 AM.<br>\n                                Para ver estadísticas en tiempo real, visita el dashboard del sistema.\n                            </p>\n                            \n                        </td>\n                    </tr>\n                    \n                    <!-- Footer -->\n                    <tr>\n                        <td style="background-color: #0052CC; padding: 30px 40px; text-align: center;">\n                            <h3 style="font-size: 28px; font-weight: 700; color: #ffffff; margin: 0 0 15px 0;">\n                                <img src="cid:{{ bausen_logo_cid }}" alt="{{ site_name }}" style="max-width: 220px; height: auto; display: block; margin: 0 auto; filter: invert(100%);" />\n                            </h3>\n                            <p style="font-size: 13px; color: #E0E0E0; margin: 10px 0;">Si tienes alguna pregunta, no dudes en contactarnos.</p>\n                            <p style="font-size: 13px; color: #ffffff; margin: 15px 0;">\n                                <a href="{{ site_url }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Portal Web</a>\n                                <span style="color: #ffffff;">•</span>\n                                <a href="mailto:{{ support_email }}" style="color: #ffffff; text-decoration: none; margin: 0 10px;">Soporte</a>\n                            </p>\n                            <p style="font-size: 12px; color: #B3D4FF; margin: 15px 0 0 0;">Copyright © {{ year }} {{ site_name }}. Todos los derechos reservados.</p>\n                        </td>\n                    </tr>\n                    \n                </table>\n                \n                <!-- Disclaimer -->\n                <table width="600" cellpadding="20" cellspacing="0" border="0" style="max-width: 600px;">\n                    <tr>\n                        <td style="text-align: center;">\n                            <p style="font-size: 12px; color: #999999; line-height: 1.5; margin: 0;">\n                                Has recibido este correo porque eres parte del proceso de reclutamiento.<br>\n                                Este es un mensaje automático, por favor no respondas directamente a este correo.\n                            </p>\n                        </td>\n                    </tr>\n                </table>\n                \n            </td>\n        </tr>\n    </table>\n    \n</body>\n</html>				t	normal	[]	2026-02-09 08:36:41.498883+00	2026-02-09 08:36:41.498912+00	\N
\.


--
-- Data for Name: profiles_profile; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.profiles_profile (id, position_title, position_description, department, location_city, location_state, is_remote, is_hybrid, salary_min, salary_max, salary_currency, salary_period, education_level, years_experience, age_min, age_max, technical_skills, soft_skills, languages, benefits, additional_requirements, status, service_type, number_of_positions, priority, desired_start_date, deadline, meeting_transcription, internal_notes, client_approved, client_approval_date, client_feedback, created_at, updated_at, completed_at, assigned_to_id, client_id, created_by_id, published_platforms, share_token, share_token_expires_at) FROM stdin;
2	Gerente de Producto	Estamos buscando a alguien creativo y estratégico que nos ayude a diseñar e impulsar nuevos productos financieros, mejorar los que ya tenemos y adaptarlos a lo que realmente necesitan nuestros clientes. Queremos a una persona que entienda el mercado, sepa analizar datos, proponga soluciones viables y rentables, y que trabaje con metodologías modernas como CANVAS. Adem├ís, es clave que sepa alinear todo con las regulaciones (como CNBV) y que pueda liderar estudios de mercado que guíen nuestras decisiones	gerencia	Morealia	Morealia	f	f	54000.00	54000.00	MXN	mensual	Licenciatura	4	20	35	["Sector financiero, especialmente en instituciones como BanRegio o Afirme", "Productos digitales financieros", "An├ílisis de datos para toma de decisiones", "Conocimiento del sistema financiero mexicano y regulaci├│n CNBV", "Extracci├│n de datos, estudios de mercado, metodolog├¡as de innovaci├│n"]	["Pensamiento estrat├®gico", "Liderazgo de proyectos", "Creatividad y orientaci├│n al cliente"]	[{"level": "Basico", "language": "Ingles"}]	Prestaciones superiores a las de ley: \r\n13% Fondo de ahorro \r\n8% Vales de despensa \r\n100% Prima vacacional \r\n30 días de aguinaldo \r\nSeguro de vida \r\nAcceso a Total Pass (actividades deportivas) \r\nBecas educativas \r\nPréstamos con tasa preferencial		approved	normal	1	high	\N	2025-12-25			f	\N		2025-11-25 19:24:19.517752+00	2025-11-25 19:24:19.517766+00	\N	7	2	1	[]	582a552c-b358-49bd-ae31-db8bc900150c	2026-02-12 17:19:54.426334+00
1	Contador Publico	Se necesita un experto en contabilidad que tenga conocimientos en contabilidad de costos.	Contabilidad	Itztapalapa	Ciudad de México	f	f	10500.00	14000.00	MXN	mensual	Licenciatura	3	24	35	["Dominio de Conpaqi", "Manejo de Envio Masivo XML", "Manejo de Extractor de Estados de Cuenta"]	["Responsable", "Puntualidad", "Trabajo en equipo", "Creatividad"]	[{"level": "Basico", "language": "Ingles"}]	- Estacionamiento\r\n- Membresia de Gym\r\n- Vales de despensa\r\n- Prestaciones de ley	Vivir cerca de la zona	pending	normal	2	medium	2025-11-19	2025-12-25		Se debe evaluar si el salario es competitivo en el mercado de la busqueda	f	\N		2025-11-19 18:11:23.063914+00	2025-11-19 18:11:23.063927+00	\N	7	2	1	[]	c5e7c607-39b1-465f-9684-fe8cb43d1a21	2026-02-12 17:19:58.030154+00
\.


--
-- Data for Name: profiles_profiledocument; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.profiles_profiledocument (id, document_type, file, description, uploaded_at, profile_id, uploaded_by_id, published_platforms) FROM stdin;
1	profile_pdf	profiles/2025/11/Template_Perfil_de_puestos_chofer_vendedor.pdf	Template de prueba	2025-11-19 18:11:23.075405+00	1	\N	[]
\.


--
-- Data for Name: profiles_profilestatushistory; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.profiles_profilestatushistory (id, from_status, to_status, notes, "timestamp", changed_by_id, profile_id) FROM stdin;
\.


--
-- Name: accounts_user_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.accounts_user_groups_id_seq', 1, false);


--
-- Name: accounts_user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.accounts_user_id_seq', 9, true);


--
-- Name: accounts_user_user_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.accounts_user_user_permissions_id_seq', 1, false);


--
-- Name: accounts_useractivity_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.accounts_useractivity_id_seq', 1, false);


--
-- Name: ai_services_aianalysishistory_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_services_aianalysishistory_id_seq', 1, false);


--
-- Name: ai_services_aiconfiguration_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_services_aiconfiguration_id_seq', 1, false);


--
-- Name: ai_services_ailog_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_services_ailog_id_seq', 12, true);


--
-- Name: ai_services_aiprompttemplate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_services_aiprompttemplate_id_seq', 1, false);


--
-- Name: ai_services_candidateprofilematching_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_services_candidateprofilematching_id_seq', 6, true);


--
-- Name: ai_services_cvanalysis_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_services_cvanalysis_id_seq', 12, true);


--
-- Name: ai_services_profilegeneration_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ai_services_profilegeneration_id_seq', 1, false);


--
-- Name: auth_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_group_id_seq', 1, false);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_group_permissions_id_seq', 1, false);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_permission_id_seq', 200, true);


--
-- Name: candidates_candidate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.candidates_candidate_id_seq', 13, true);


--
-- Name: candidates_candidatedocument_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.candidates_candidatedocument_id_seq', 12, true);


--
-- Name: candidates_candidatenote_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.candidates_candidatenote_id_seq', 1, false);


--
-- Name: candidates_candidateprofile_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.candidates_candidateprofile_id_seq', 6, true);


--
-- Name: candidates_candidatestatushistory_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.candidates_candidatestatushistory_id_seq', 1, false);


--
-- Name: clients_client_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.clients_client_id_seq', 2, true);


--
-- Name: clients_contactperson_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.clients_contactperson_id_seq', 1, false);


--
-- Name: clients_sharedlink_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.clients_sharedlink_id_seq', 1, false);


--
-- Name: django_admin_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_admin_log_id_seq', 11, true);


--
-- Name: django_celery_beat_clockedschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_beat_clockedschedule_id_seq', 1, false);


--
-- Name: django_celery_beat_crontabschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_beat_crontabschedule_id_seq', 1, false);


--
-- Name: django_celery_beat_intervalschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_beat_intervalschedule_id_seq', 1, false);


--
-- Name: django_celery_beat_periodictask_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_beat_periodictask_id_seq', 1, false);


--
-- Name: django_celery_beat_solarschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_beat_solarschedule_id_seq', 1, false);


--
-- Name: django_celery_results_chordcounter_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_results_chordcounter_id_seq', 1, false);


--
-- Name: django_celery_results_groupresult_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_results_groupresult_id_seq', 1, false);


--
-- Name: django_celery_results_taskresult_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_celery_results_taskresult_id_seq', 1, false);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_content_type_id_seq', 50, true);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_migrations_id_seq', 70, true);


--
-- Name: documents_documentlog_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.documents_documentlog_id_seq', 1, false);


--
-- Name: documents_documentsection_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.documents_documentsection_id_seq', 1, false);


--
-- Name: documents_documentsharelink_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.documents_documentsharelink_id_seq', 1, true);


--
-- Name: documents_documenttemplate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.documents_documenttemplate_id_seq', 1, false);


--
-- Name: documents_generateddocument_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.documents_generateddocument_id_seq', 1, false);


--
-- Name: evaluations_candidateevaluation_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.evaluations_candidateevaluation_id_seq', 1, true);


--
-- Name: evaluations_evaluationanswer_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.evaluations_evaluationanswer_id_seq', 1, false);


--
-- Name: evaluations_evaluationcomment_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.evaluations_evaluationcomment_id_seq', 1, false);


--
-- Name: evaluations_evaluationquestion_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.evaluations_evaluationquestion_id_seq', 1, false);


--
-- Name: evaluations_evaluationtemplate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.evaluations_evaluationtemplate_id_seq', 3, true);


--
-- Name: notifications_emaillog_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.notifications_emaillog_id_seq', 3, true);


--
-- Name: notifications_notification_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.notifications_notification_id_seq', 1, false);


--
-- Name: notifications_notificationpreference_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.notifications_notificationpreference_id_seq', 1, false);


--
-- Name: notifications_notificationtemplate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.notifications_notificationtemplate_id_seq', 6, true);


--
-- Name: profiles_profile_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.profiles_profile_id_seq', 2, true);


--
-- Name: profiles_profiledocument_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.profiles_profiledocument_id_seq', 1, true);


--
-- Name: profiles_profilestatushistory_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.profiles_profilestatushistory_id_seq', 1, false);


--
-- Name: accounts_user accounts_user_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user
    ADD CONSTRAINT accounts_user_email_key UNIQUE (email);


--
-- Name: accounts_user_groups accounts_user_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_groups
    ADD CONSTRAINT accounts_user_groups_pkey PRIMARY KEY (id);


--
-- Name: accounts_user_groups accounts_user_groups_user_id_group_id_59c0b32f_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_groups
    ADD CONSTRAINT accounts_user_groups_user_id_group_id_59c0b32f_uniq UNIQUE (user_id, group_id);


--
-- Name: accounts_user accounts_user_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user
    ADD CONSTRAINT accounts_user_pkey PRIMARY KEY (id);


--
-- Name: accounts_user_user_permissions accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_user_permissions
    ADD CONSTRAINT accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq UNIQUE (user_id, permission_id);


--
-- Name: accounts_user_user_permissions accounts_user_user_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_user_permissions
    ADD CONSTRAINT accounts_user_user_permissions_pkey PRIMARY KEY (id);


--
-- Name: accounts_useractivity accounts_useractivity_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_useractivity
    ADD CONSTRAINT accounts_useractivity_pkey PRIMARY KEY (id);


--
-- Name: ai_services_aianalysishistory ai_services_aianalysishistory_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aianalysishistory
    ADD CONSTRAINT ai_services_aianalysishistory_pkey PRIMARY KEY (id);


--
-- Name: ai_services_aiconfiguration ai_services_aiconfiguration_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aiconfiguration
    ADD CONSTRAINT ai_services_aiconfiguration_pkey PRIMARY KEY (id);


--
-- Name: ai_services_ailog ai_services_ailog_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_ailog
    ADD CONSTRAINT ai_services_ailog_pkey PRIMARY KEY (id);


--
-- Name: ai_services_aiprompttemplate ai_services_aiprompttemplate_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aiprompttemplate
    ADD CONSTRAINT ai_services_aiprompttemplate_name_key UNIQUE (name);


--
-- Name: ai_services_aiprompttemplate ai_services_aiprompttemplate_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aiprompttemplate
    ADD CONSTRAINT ai_services_aiprompttemplate_pkey PRIMARY KEY (id);


--
-- Name: ai_services_candidateprofilematching ai_services_candidatepro_candidate_id_profile_id_e686cc1c_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_candidateprofilematching
    ADD CONSTRAINT ai_services_candidatepro_candidate_id_profile_id_e686cc1c_uniq UNIQUE (candidate_id, profile_id);


--
-- Name: ai_services_candidateprofilematching ai_services_candidateprofilematching_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_candidateprofilematching
    ADD CONSTRAINT ai_services_candidateprofilematching_pkey PRIMARY KEY (id);


--
-- Name: ai_services_cvanalysis ai_services_cvanalysis_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_cvanalysis
    ADD CONSTRAINT ai_services_cvanalysis_pkey PRIMARY KEY (id);


--
-- Name: ai_services_profilegeneration ai_services_profilegeneration_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_profilegeneration
    ADD CONSTRAINT ai_services_profilegeneration_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_name_key UNIQUE (name);


--
-- Name: auth_group_permissions auth_group_permissions_group_id_permission_id_0cd325b0_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_permission_id_0cd325b0_uniq UNIQUE (group_id, permission_id);


--
-- Name: auth_group_permissions auth_group_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_pkey PRIMARY KEY (id);


--
-- Name: auth_permission auth_permission_content_type_id_codename_01ab375a_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_codename_01ab375a_uniq UNIQUE (content_type_id, codename);


--
-- Name: auth_permission auth_permission_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_pkey PRIMARY KEY (id);


--
-- Name: candidates_candidate candidates_candidate_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidate
    ADD CONSTRAINT candidates_candidate_email_key UNIQUE (email);


--
-- Name: candidates_candidate candidates_candidate_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidate
    ADD CONSTRAINT candidates_candidate_pkey PRIMARY KEY (id);


--
-- Name: candidates_candidatedocument candidates_candidatedocument_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatedocument
    ADD CONSTRAINT candidates_candidatedocument_pkey PRIMARY KEY (id);


--
-- Name: candidates_candidatenote candidates_candidatenote_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatenote
    ADD CONSTRAINT candidates_candidatenote_pkey PRIMARY KEY (id);


--
-- Name: candidates_candidateprofile candidates_candidateprof_candidate_id_profile_id_c3c8a428_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidateprofile
    ADD CONSTRAINT candidates_candidateprof_candidate_id_profile_id_c3c8a428_uniq UNIQUE (candidate_id, profile_id);


--
-- Name: candidates_candidateprofile candidates_candidateprofile_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidateprofile
    ADD CONSTRAINT candidates_candidateprofile_pkey PRIMARY KEY (id);


--
-- Name: candidates_candidatestatushistory candidates_candidatestatushistory_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatestatushistory
    ADD CONSTRAINT candidates_candidatestatushistory_pkey PRIMARY KEY (id);


--
-- Name: clients_client clients_client_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_client
    ADD CONSTRAINT clients_client_pkey PRIMARY KEY (id);


--
-- Name: clients_client clients_client_rfc_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_client
    ADD CONSTRAINT clients_client_rfc_key UNIQUE (rfc);


--
-- Name: clients_client clients_client_share_token_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_client
    ADD CONSTRAINT clients_client_share_token_key UNIQUE (share_token);


--
-- Name: clients_contactperson clients_contactperson_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_contactperson
    ADD CONSTRAINT clients_contactperson_pkey PRIMARY KEY (id);


--
-- Name: clients_sharedlink clients_sharedlink_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_sharedlink
    ADD CONSTRAINT clients_sharedlink_pkey PRIMARY KEY (id);


--
-- Name: clients_sharedlink clients_sharedlink_token_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_sharedlink
    ADD CONSTRAINT clients_sharedlink_token_key UNIQUE (token);


--
-- Name: django_admin_log django_admin_log_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_clockedschedule django_celery_beat_clockedschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_clockedschedule
    ADD CONSTRAINT django_celery_beat_clockedschedule_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_crontabschedule django_celery_beat_crontabschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_crontabschedule
    ADD CONSTRAINT django_celery_beat_crontabschedule_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_intervalschedule django_celery_beat_intervalschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_intervalschedule
    ADD CONSTRAINT django_celery_beat_intervalschedule_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_periodictask django_celery_beat_periodictask_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_periodictask_name_key UNIQUE (name);


--
-- Name: django_celery_beat_periodictask django_celery_beat_periodictask_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_periodictask_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_periodictasks django_celery_beat_periodictasks_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_periodictasks
    ADD CONSTRAINT django_celery_beat_periodictasks_pkey PRIMARY KEY (ident);


--
-- Name: django_celery_beat_solarschedule django_celery_beat_solar_event_latitude_longitude_ba64999a_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_solarschedule
    ADD CONSTRAINT django_celery_beat_solar_event_latitude_longitude_ba64999a_uniq UNIQUE (event, latitude, longitude);


--
-- Name: django_celery_beat_solarschedule django_celery_beat_solarschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_solarschedule
    ADD CONSTRAINT django_celery_beat_solarschedule_pkey PRIMARY KEY (id);


--
-- Name: django_celery_results_chordcounter django_celery_results_chordcounter_group_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_results_chordcounter
    ADD CONSTRAINT django_celery_results_chordcounter_group_id_key UNIQUE (group_id);


--
-- Name: django_celery_results_chordcounter django_celery_results_chordcounter_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_results_chordcounter
    ADD CONSTRAINT django_celery_results_chordcounter_pkey PRIMARY KEY (id);


--
-- Name: django_celery_results_groupresult django_celery_results_groupresult_group_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_results_groupresult
    ADD CONSTRAINT django_celery_results_groupresult_group_id_key UNIQUE (group_id);


--
-- Name: django_celery_results_groupresult django_celery_results_groupresult_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_results_groupresult
    ADD CONSTRAINT django_celery_results_groupresult_pkey PRIMARY KEY (id);


--
-- Name: django_celery_results_taskresult django_celery_results_taskresult_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_results_taskresult
    ADD CONSTRAINT django_celery_results_taskresult_pkey PRIMARY KEY (id);


--
-- Name: django_celery_results_taskresult django_celery_results_taskresult_task_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_results_taskresult
    ADD CONSTRAINT django_celery_results_taskresult_task_id_key UNIQUE (task_id);


--
-- Name: django_content_type django_content_type_app_label_model_76bd3d3b_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_app_label_model_76bd3d3b_uniq UNIQUE (app_label, model);


--
-- Name: django_content_type django_content_type_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_pkey PRIMARY KEY (id);


--
-- Name: django_migrations django_migrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_migrations
    ADD CONSTRAINT django_migrations_pkey PRIMARY KEY (id);


--
-- Name: django_session django_session_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_session
    ADD CONSTRAINT django_session_pkey PRIMARY KEY (session_key);


--
-- Name: documents_documentlog documents_documentlog_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentlog
    ADD CONSTRAINT documents_documentlog_pkey PRIMARY KEY (id);


--
-- Name: documents_documentsection documents_documentsection_code_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentsection
    ADD CONSTRAINT documents_documentsection_code_key UNIQUE (code);


--
-- Name: documents_documentsection documents_documentsection_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentsection
    ADD CONSTRAINT documents_documentsection_pkey PRIMARY KEY (id);


--
-- Name: documents_documentsharelink documents_documentsharelink_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentsharelink
    ADD CONSTRAINT documents_documentsharelink_pkey PRIMARY KEY (id);


--
-- Name: documents_documentsharelink documents_documentsharelink_token_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentsharelink
    ADD CONSTRAINT documents_documentsharelink_token_key UNIQUE (token);


--
-- Name: documents_documenttemplate documents_documenttemplate_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documenttemplate
    ADD CONSTRAINT documents_documenttemplate_pkey PRIMARY KEY (id);


--
-- Name: documents_generateddocument documents_generateddocument_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_generateddocument
    ADD CONSTRAINT documents_generateddocument_pkey PRIMARY KEY (id);


--
-- Name: evaluations_candidateevaluation evaluations_candidateeva_candidate_id_template_id_47173607_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_candidateevaluation
    ADD CONSTRAINT evaluations_candidateeva_candidate_id_template_id_47173607_uniq UNIQUE (candidate_id, template_id, assigned_at);


--
-- Name: evaluations_candidateevaluation evaluations_candidateevaluation_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_candidateevaluation
    ADD CONSTRAINT evaluations_candidateevaluation_pkey PRIMARY KEY (id);


--
-- Name: evaluations_evaluationanswer evaluations_evaluationan_evaluation_id_question_i_0ee1f1e2_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationanswer
    ADD CONSTRAINT evaluations_evaluationan_evaluation_id_question_i_0ee1f1e2_uniq UNIQUE (evaluation_id, question_id);


--
-- Name: evaluations_evaluationanswer evaluations_evaluationanswer_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationanswer
    ADD CONSTRAINT evaluations_evaluationanswer_pkey PRIMARY KEY (id);


--
-- Name: evaluations_evaluationcomment evaluations_evaluationcomment_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationcomment
    ADD CONSTRAINT evaluations_evaluationcomment_pkey PRIMARY KEY (id);


--
-- Name: evaluations_evaluationquestion evaluations_evaluationquestion_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationquestion
    ADD CONSTRAINT evaluations_evaluationquestion_pkey PRIMARY KEY (id);


--
-- Name: evaluations_evaluationtemplate evaluations_evaluationtemplate_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationtemplate
    ADD CONSTRAINT evaluations_evaluationtemplate_pkey PRIMARY KEY (id);


--
-- Name: evaluations_evaluationtemplate evaluations_evaluationtemplate_share_token_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationtemplate
    ADD CONSTRAINT evaluations_evaluationtemplate_share_token_key UNIQUE (share_token);


--
-- Name: notifications_emaillog notifications_emaillog_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_emaillog
    ADD CONSTRAINT notifications_emaillog_pkey PRIMARY KEY (id);


--
-- Name: notifications_notification notifications_notification_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notification
    ADD CONSTRAINT notifications_notification_pkey PRIMARY KEY (id);


--
-- Name: notifications_notificationpreference notifications_notificationpreference_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notificationpreference
    ADD CONSTRAINT notifications_notificationpreference_pkey PRIMARY KEY (id);


--
-- Name: notifications_notificationpreference notifications_notificationpreference_user_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notificationpreference
    ADD CONSTRAINT notifications_notificationpreference_user_id_key UNIQUE (user_id);


--
-- Name: notifications_notificationtemplate notifications_notificationtemplate_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notificationtemplate
    ADD CONSTRAINT notifications_notificationtemplate_name_key UNIQUE (name);


--
-- Name: notifications_notificationtemplate notifications_notificationtemplate_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notificationtemplate
    ADD CONSTRAINT notifications_notificationtemplate_pkey PRIMARY KEY (id);


--
-- Name: profiles_profile profiles_profile_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profile
    ADD CONSTRAINT profiles_profile_pkey PRIMARY KEY (id);


--
-- Name: profiles_profile profiles_profile_share_token_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profile
    ADD CONSTRAINT profiles_profile_share_token_key UNIQUE (share_token);


--
-- Name: profiles_profiledocument profiles_profiledocument_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profiledocument
    ADD CONSTRAINT profiles_profiledocument_pkey PRIMARY KEY (id);


--
-- Name: profiles_profilestatushistory profiles_profilestatushistory_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profilestatushistory
    ADD CONSTRAINT profiles_profilestatushistory_pkey PRIMARY KEY (id);


--
-- Name: accounts_user_email_b2644a56_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX accounts_user_email_b2644a56_like ON public.accounts_user USING btree (email varchar_pattern_ops);


--
-- Name: accounts_user_groups_group_id_bd11a704; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX accounts_user_groups_group_id_bd11a704 ON public.accounts_user_groups USING btree (group_id);


--
-- Name: accounts_user_groups_user_id_52b62117; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX accounts_user_groups_user_id_52b62117 ON public.accounts_user_groups USING btree (user_id);


--
-- Name: accounts_user_user_permissions_permission_id_113bb443; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX accounts_user_user_permissions_permission_id_113bb443 ON public.accounts_user_user_permissions USING btree (permission_id);


--
-- Name: accounts_user_user_permissions_user_id_e4f0a161; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX accounts_user_user_permissions_user_id_e4f0a161 ON public.accounts_user_user_permissions USING btree (user_id);


--
-- Name: accounts_useractivity_user_id_4dd2bb87; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX accounts_useractivity_user_id_4dd2bb87 ON public.accounts_useractivity USING btree (user_id);


--
-- Name: ai_services_action_163c1d_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_action_163c1d_idx ON public.ai_services_ailog USING btree (action);


--
-- Name: ai_services_aianalysishistory_candidate_id_32114389; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_aianalysishistory_candidate_id_32114389 ON public.ai_services_aianalysishistory USING btree (candidate_id);


--
-- Name: ai_services_aianalysishistory_created_by_id_c8fce608; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_aianalysishistory_created_by_id_c8fce608 ON public.ai_services_aianalysishistory USING btree (created_by_id);


--
-- Name: ai_services_aianalysishistory_profile_id_68304c8a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_aianalysishistory_profile_id_68304c8a ON public.ai_services_aianalysishistory USING btree (profile_id);


--
-- Name: ai_services_aiconfiguration_updated_by_id_9d3e232a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_aiconfiguration_updated_by_id_9d3e232a ON public.ai_services_aiconfiguration USING btree (updated_by_id);


--
-- Name: ai_services_ailog_candidate_id_204f0c92; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_ailog_candidate_id_204f0c92 ON public.ai_services_ailog USING btree (candidate_id);


--
-- Name: ai_services_ailog_created_by_id_c7a0754b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_ailog_created_by_id_c7a0754b ON public.ai_services_ailog USING btree (created_by_id);


--
-- Name: ai_services_ailog_profile_id_9ca37259; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_ailog_profile_id_9ca37259 ON public.ai_services_ailog USING btree (profile_id);


--
-- Name: ai_services_aiprompttemplate_created_by_id_6bb3bf04; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_aiprompttemplate_created_by_id_6bb3bf04 ON public.ai_services_aiprompttemplate USING btree (created_by_id);


--
-- Name: ai_services_aiprompttemplate_name_35cfed0f_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_aiprompttemplate_name_35cfed0f_like ON public.ai_services_aiprompttemplate USING btree (name varchar_pattern_ops);


--
-- Name: ai_services_analysi_9cfb2c_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_analysi_9cfb2c_idx ON public.ai_services_aianalysishistory USING btree (analysis_type);


--
-- Name: ai_services_candida_c1ede1_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_candida_c1ede1_idx ON public.ai_services_candidateprofilematching USING btree (candidate_id);


--
-- Name: ai_services_candida_ce5414_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_candida_ce5414_idx ON public.ai_services_ailog USING btree (candidate_id);


--
-- Name: ai_services_candida_e82b5f_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_candida_e82b5f_idx ON public.ai_services_cvanalysis USING btree (candidate_id);


--
-- Name: ai_services_candida_fe2d5c_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_candida_fe2d5c_idx ON public.ai_services_aianalysishistory USING btree (candidate_id);


--
-- Name: ai_services_candidateprofilematching_candidate_id_0a722bba; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_candidateprofilematching_candidate_id_0a722bba ON public.ai_services_candidateprofilematching USING btree (candidate_id);


--
-- Name: ai_services_candidateprofilematching_created_by_id_b20427b1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_candidateprofilematching_created_by_id_b20427b1 ON public.ai_services_candidateprofilematching USING btree (created_by_id);


--
-- Name: ai_services_candidateprofilematching_profile_id_15b8c406; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_candidateprofilematching_profile_id_15b8c406 ON public.ai_services_candidateprofilematching USING btree (profile_id);


--
-- Name: ai_services_created_083418_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_created_083418_idx ON public.ai_services_candidateprofilematching USING btree (created_at DESC);


--
-- Name: ai_services_created_111ed9_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_created_111ed9_idx ON public.ai_services_cvanalysis USING btree (created_at DESC);


--
-- Name: ai_services_created_454e36_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_created_454e36_idx ON public.ai_services_profilegeneration USING btree (created_at DESC);


--
-- Name: ai_services_created_7ac9d5_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_created_7ac9d5_idx ON public.ai_services_ailog USING btree (created_at DESC);


--
-- Name: ai_services_created_a9ecdb_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_created_a9ecdb_idx ON public.ai_services_aianalysishistory USING btree (created_at DESC);


--
-- Name: ai_services_cvanalysis_candidate_id_79282286; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_cvanalysis_candidate_id_79282286 ON public.ai_services_cvanalysis USING btree (candidate_id);


--
-- Name: ai_services_cvanalysis_created_by_id_825971b2; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_cvanalysis_created_by_id_825971b2 ON public.ai_services_cvanalysis USING btree (created_by_id);


--
-- Name: ai_services_overall_dd7110_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_overall_dd7110_idx ON public.ai_services_candidateprofilematching USING btree (overall_score DESC);


--
-- Name: ai_services_profile_10dc8a_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_profile_10dc8a_idx ON public.ai_services_aianalysishistory USING btree (profile_id);


--
-- Name: ai_services_profile_c3e298_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_profile_c3e298_idx ON public.ai_services_ailog USING btree (profile_id);


--
-- Name: ai_services_profile_dd62e8_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_profile_dd62e8_idx ON public.ai_services_candidateprofilematching USING btree (profile_id);


--
-- Name: ai_services_profile_f20b0e_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_profile_f20b0e_idx ON public.ai_services_profilegeneration USING btree (profile_id);


--
-- Name: ai_services_profilegeneration_created_by_id_7b54ba17; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_profilegeneration_created_by_id_7b54ba17 ON public.ai_services_profilegeneration USING btree (created_by_id);


--
-- Name: ai_services_profilegeneration_profile_id_876cd86e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_profilegeneration_profile_id_876cd86e ON public.ai_services_profilegeneration USING btree (profile_id);


--
-- Name: ai_services_status_b3ba43_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_status_b3ba43_idx ON public.ai_services_profilegeneration USING btree (status);


--
-- Name: ai_services_status_fe84df_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_services_status_fe84df_idx ON public.ai_services_cvanalysis USING btree (status);


--
-- Name: auth_group_name_a6ea08ec_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_name_a6ea08ec_like ON public.auth_group USING btree (name varchar_pattern_ops);


--
-- Name: auth_group_permissions_group_id_b120cbf9; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_permissions_group_id_b120cbf9 ON public.auth_group_permissions USING btree (group_id);


--
-- Name: auth_group_permissions_permission_id_84c5c92e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_permissions_permission_id_84c5c92e ON public.auth_group_permissions USING btree (permission_id);


--
-- Name: auth_permission_content_type_id_2f476e4b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_permission_content_type_id_2f476e4b ON public.auth_permission USING btree (content_type_id);


--
-- Name: candidates__created_d94c2e_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates__created_d94c2e_idx ON public.candidates_candidate USING btree (created_at DESC);


--
-- Name: candidates__email_188e48_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates__email_188e48_idx ON public.candidates_candidate USING btree (email);


--
-- Name: candidates__last_na_35ea62_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates__last_na_35ea62_idx ON public.candidates_candidate USING btree (last_name, first_name);


--
-- Name: candidates__status_0f124f_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates__status_0f124f_idx ON public.candidates_candidate USING btree (status);


--
-- Name: candidates_candidate_assigned_to_id_26305a96; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidate_assigned_to_id_26305a96 ON public.candidates_candidate USING btree (assigned_to_id);


--
-- Name: candidates_candidate_created_by_id_6646b89f; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidate_created_by_id_6646b89f ON public.candidates_candidate USING btree (created_by_id);


--
-- Name: candidates_candidate_email_47dd07ac_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidate_email_47dd07ac_like ON public.candidates_candidate USING btree (email varchar_pattern_ops);


--
-- Name: candidates_candidatedocument_candidate_id_6a02b421; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidatedocument_candidate_id_6a02b421 ON public.candidates_candidatedocument USING btree (candidate_id);


--
-- Name: candidates_candidatedocument_uploaded_by_id_c1694b33; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidatedocument_uploaded_by_id_c1694b33 ON public.candidates_candidatedocument USING btree (uploaded_by_id);


--
-- Name: candidates_candidatenote_candidate_id_26e6c7d0; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidatenote_candidate_id_26e6c7d0 ON public.candidates_candidatenote USING btree (candidate_id);


--
-- Name: candidates_candidatenote_created_by_id_824ee4b7; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidatenote_created_by_id_824ee4b7 ON public.candidates_candidatenote USING btree (created_by_id);


--
-- Name: candidates_candidateprofile_candidate_id_f62c56b2; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidateprofile_candidate_id_f62c56b2 ON public.candidates_candidateprofile USING btree (candidate_id);


--
-- Name: candidates_candidateprofile_profile_id_dced7f64; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidateprofile_profile_id_dced7f64 ON public.candidates_candidateprofile USING btree (profile_id);


--
-- Name: candidates_candidatestatushistory_candidate_id_674444ad; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidatestatushistory_candidate_id_674444ad ON public.candidates_candidatestatushistory USING btree (candidate_id);


--
-- Name: candidates_candidatestatushistory_changed_by_id_875e918f; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX candidates_candidatestatushistory_changed_by_id_875e918f ON public.candidates_candidatestatushistory USING btree (changed_by_id);


--
-- Name: clients_client_assigned_to_id_c92fc76e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clients_client_assigned_to_id_c92fc76e ON public.clients_client USING btree (assigned_to_id);


--
-- Name: clients_client_created_by_id_c8f840e4; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clients_client_created_by_id_c8f840e4 ON public.clients_client USING btree (created_by_id);


--
-- Name: clients_client_rfc_f69145f9_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clients_client_rfc_f69145f9_like ON public.clients_client USING btree (rfc varchar_pattern_ops);


--
-- Name: clients_contactperson_client_id_202b5343; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clients_contactperson_client_id_202b5343 ON public.clients_contactperson USING btree (client_id);


--
-- Name: clients_sharedlink_client_id_99160dde; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clients_sharedlink_client_id_99160dde ON public.clients_sharedlink USING btree (client_id);


--
-- Name: clients_sharedlink_created_by_id_064ae660; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clients_sharedlink_created_by_id_064ae660 ON public.clients_sharedlink USING btree (created_by_id);


--
-- Name: django_admin_log_content_type_id_c4bce8eb; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_admin_log_content_type_id_c4bce8eb ON public.django_admin_log USING btree (content_type_id);


--
-- Name: django_admin_log_user_id_c564eba6; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_admin_log_user_id_c564eba6 ON public.django_admin_log USING btree (user_id);


--
-- Name: django_cele_date_cr_bd6c1d_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_cele_date_cr_bd6c1d_idx ON public.django_celery_results_groupresult USING btree (date_created);


--
-- Name: django_cele_date_cr_f04a50_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_cele_date_cr_f04a50_idx ON public.django_celery_results_taskresult USING btree (date_created);


--
-- Name: django_cele_date_do_caae0e_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_cele_date_do_caae0e_idx ON public.django_celery_results_groupresult USING btree (date_done);


--
-- Name: django_cele_date_do_f59aad_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_cele_date_do_f59aad_idx ON public.django_celery_results_taskresult USING btree (date_done);


--
-- Name: django_cele_status_9b6201_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_cele_status_9b6201_idx ON public.django_celery_results_taskresult USING btree (status);


--
-- Name: django_cele_task_na_08aec9_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_cele_task_na_08aec9_idx ON public.django_celery_results_taskresult USING btree (task_name);


--
-- Name: django_cele_worker_d54dd8_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_cele_worker_d54dd8_idx ON public.django_celery_results_taskresult USING btree (worker);


--
-- Name: django_celery_beat_periodictask_clocked_id_47a69f82; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_beat_periodictask_clocked_id_47a69f82 ON public.django_celery_beat_periodictask USING btree (clocked_id);


--
-- Name: django_celery_beat_periodictask_crontab_id_d3cba168; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_beat_periodictask_crontab_id_d3cba168 ON public.django_celery_beat_periodictask USING btree (crontab_id);


--
-- Name: django_celery_beat_periodictask_interval_id_a8ca27da; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_beat_periodictask_interval_id_a8ca27da ON public.django_celery_beat_periodictask USING btree (interval_id);


--
-- Name: django_celery_beat_periodictask_name_265a36b7_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_beat_periodictask_name_265a36b7_like ON public.django_celery_beat_periodictask USING btree (name varchar_pattern_ops);


--
-- Name: django_celery_beat_periodictask_solar_id_a87ce72c; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_beat_periodictask_solar_id_a87ce72c ON public.django_celery_beat_periodictask USING btree (solar_id);


--
-- Name: django_celery_results_chordcounter_group_id_1f70858c_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_results_chordcounter_group_id_1f70858c_like ON public.django_celery_results_chordcounter USING btree (group_id varchar_pattern_ops);


--
-- Name: django_celery_results_groupresult_group_id_a085f1a9_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_results_groupresult_group_id_a085f1a9_like ON public.django_celery_results_groupresult USING btree (group_id varchar_pattern_ops);


--
-- Name: django_celery_results_taskresult_task_id_de0d95bf_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_celery_results_taskresult_task_id_de0d95bf_like ON public.django_celery_results_taskresult USING btree (task_id varchar_pattern_ops);


--
-- Name: django_session_expire_date_a5c62663; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_session_expire_date_a5c62663 ON public.django_session USING btree (expire_date);


--
-- Name: django_session_session_key_c0390e0f_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_session_session_key_c0390e0f_like ON public.django_session USING btree (session_key varchar_pattern_ops);


--
-- Name: documents_d_action_55adea_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_action_55adea_idx ON public.documents_documentlog USING btree (action);


--
-- Name: documents_d_candida_23f4f8_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_candida_23f4f8_idx ON public.documents_documentsharelink USING btree (candidate_id);


--
-- Name: documents_d_created_3285a7_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_created_3285a7_idx ON public.documents_documentsharelink USING btree (created_at DESC);


--
-- Name: documents_d_documen_329e75_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_documen_329e75_idx ON public.documents_documenttemplate USING btree (document_type, is_active);


--
-- Name: documents_d_documen_5f6c2f_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_documen_5f6c2f_idx ON public.documents_documentlog USING btree (document_id, created_at DESC);


--
-- Name: documents_d_expires_aeb75f_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_expires_aeb75f_idx ON public.documents_documentsharelink USING btree (expires_at);


--
-- Name: documents_d_is_defa_7699cf_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_is_defa_7699cf_idx ON public.documents_documenttemplate USING btree (is_default);


--
-- Name: documents_d_status_fa41e1_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_status_fa41e1_idx ON public.documents_documentsharelink USING btree (status);


--
-- Name: documents_d_token_3e71bc_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_d_token_3e71bc_idx ON public.documents_documentsharelink USING btree (token);


--
-- Name: documents_documentlog_document_id_9401ca14; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_documentlog_document_id_9401ca14 ON public.documents_documentlog USING btree (document_id);


--
-- Name: documents_documentlog_user_id_aab1c269; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_documentlog_user_id_aab1c269 ON public.documents_documentlog USING btree (user_id);


--
-- Name: documents_documentsection_code_49e643d3_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_documentsection_code_49e643d3_like ON public.documents_documentsection USING btree (code varchar_pattern_ops);


--
-- Name: documents_documentsharelink_candidate_id_1c0f0563; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_documentsharelink_candidate_id_1c0f0563 ON public.documents_documentsharelink USING btree (candidate_id);


--
-- Name: documents_documentsharelink_created_by_id_f55d9d85; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_documentsharelink_created_by_id_f55d9d85 ON public.documents_documentsharelink USING btree (created_by_id);


--
-- Name: documents_documentsharelink_token_8ef3f0fc_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_documentsharelink_token_8ef3f0fc_like ON public.documents_documentsharelink USING btree (token varchar_pattern_ops);


--
-- Name: documents_documenttemplate_created_by_id_fce09d26; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_documenttemplate_created_by_id_fce09d26 ON public.documents_documenttemplate USING btree (created_by_id);


--
-- Name: documents_g_candida_6e4628_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_g_candida_6e4628_idx ON public.documents_generateddocument USING btree (candidate_id);


--
-- Name: documents_g_created_bb89b4_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_g_created_bb89b4_idx ON public.documents_generateddocument USING btree (created_at DESC);


--
-- Name: documents_g_generat_39e0c1_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_g_generat_39e0c1_idx ON public.documents_generateddocument USING btree (generated_by_id, created_at DESC);


--
-- Name: documents_g_profile_ad06b8_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_g_profile_ad06b8_idx ON public.documents_generateddocument USING btree (profile_id);


--
-- Name: documents_g_status_352d42_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_g_status_352d42_idx ON public.documents_generateddocument USING btree (status);


--
-- Name: documents_generateddocument_candidate_id_7391b3da; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_generateddocument_candidate_id_7391b3da ON public.documents_generateddocument USING btree (candidate_id);


--
-- Name: documents_generateddocument_generated_by_id_694e5b24; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_generateddocument_generated_by_id_694e5b24 ON public.documents_generateddocument USING btree (generated_by_id);


--
-- Name: documents_generateddocument_parent_document_id_79b21f36; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_generateddocument_parent_document_id_79b21f36 ON public.documents_generateddocument USING btree (parent_document_id);


--
-- Name: documents_generateddocument_profile_id_8f05cb1a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_generateddocument_profile_id_8f05cb1a ON public.documents_generateddocument USING btree (profile_id);


--
-- Name: documents_generateddocument_template_id_2929174a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX documents_generateddocument_template_id_2929174a ON public.documents_generateddocument USING btree (template_id);


--
-- Name: evaluations_candida_919993_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_candida_919993_idx ON public.evaluations_candidateevaluation USING btree (candidate_id, status);


--
-- Name: evaluations_candidateevaluation_assigned_by_id_6ba8153a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_candidateevaluation_assigned_by_id_6ba8153a ON public.evaluations_candidateevaluation USING btree (assigned_by_id);


--
-- Name: evaluations_candidateevaluation_candidate_id_1240d93f; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_candidateevaluation_candidate_id_1240d93f ON public.evaluations_candidateevaluation USING btree (candidate_id);


--
-- Name: evaluations_candidateevaluation_reviewed_by_id_f228a9f2; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_candidateevaluation_reviewed_by_id_f228a9f2 ON public.evaluations_candidateevaluation USING btree (reviewed_by_id);


--
-- Name: evaluations_candidateevaluation_template_id_a5eecbd4; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_candidateevaluation_template_id_a5eecbd4 ON public.evaluations_candidateevaluation USING btree (template_id);


--
-- Name: evaluations_categor_012923_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_categor_012923_idx ON public.evaluations_evaluationtemplate USING btree (category, is_active);


--
-- Name: evaluations_created_383509_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_created_383509_idx ON public.evaluations_evaluationtemplate USING btree (created_at);


--
-- Name: evaluations_evaluat_2e5922_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluat_2e5922_idx ON public.evaluations_evaluationanswer USING btree (evaluation_id, question_id);


--
-- Name: evaluations_evaluationanswer_evaluation_id_e69cdf5c; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationanswer_evaluation_id_e69cdf5c ON public.evaluations_evaluationanswer USING btree (evaluation_id);


--
-- Name: evaluations_evaluationanswer_question_id_de33675f; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationanswer_question_id_de33675f ON public.evaluations_evaluationanswer USING btree (question_id);


--
-- Name: evaluations_evaluationcomment_evaluation_id_0f9d5c40; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationcomment_evaluation_id_0f9d5c40 ON public.evaluations_evaluationcomment USING btree (evaluation_id);


--
-- Name: evaluations_evaluationcomment_user_id_dd59b72e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationcomment_user_id_dd59b72e ON public.evaluations_evaluationcomment USING btree (user_id);


--
-- Name: evaluations_evaluationquestion_template_id_657e2982; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationquestion_template_id_657e2982 ON public.evaluations_evaluationquestion USING btree (template_id);


--
-- Name: evaluations_evaluationtemplate_created_by_id_7bb91c05; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationtemplate_created_by_id_7bb91c05 ON public.evaluations_evaluationtemplate USING btree (created_by_id);


--
-- Name: evaluations_evaluationtemplate_profile_id_25542dbb; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationtemplate_profile_id_25542dbb ON public.evaluations_evaluationtemplate USING btree (profile_id);


--
-- Name: evaluations_evaluationtemplate_share_token_01a8a116_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_evaluationtemplate_share_token_01a8a116_like ON public.evaluations_evaluationtemplate USING btree (share_token varchar_pattern_ops);


--
-- Name: evaluations_status_bf53b0_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_status_bf53b0_idx ON public.evaluations_candidateevaluation USING btree (status, assigned_at);


--
-- Name: evaluations_templat_b6e6a5_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_templat_b6e6a5_idx ON public.evaluations_candidateevaluation USING btree (template_id);


--
-- Name: evaluations_templat_f7b15c_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX evaluations_templat_f7b15c_idx ON public.evaluations_evaluationquestion USING btree (template_id, "order");


--
-- Name: notificatio_categor_109bef_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_categor_109bef_idx ON public.notifications_notificationtemplate USING btree (category, is_active);


--
-- Name: notificatio_created_46ad24_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_created_46ad24_idx ON public.notifications_notification USING btree (created_at);


--
-- Name: notificatio_created_eaa7a4_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_created_eaa7a4_idx ON public.notifications_emaillog USING btree (created_at);


--
-- Name: notificatio_name_05069a_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_name_05069a_idx ON public.notifications_notificationtemplate USING btree (name);


--
-- Name: notificatio_recipie_564b1f_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_recipie_564b1f_idx ON public.notifications_notification USING btree (recipient_id, read_at);


--
-- Name: notificatio_recipie_d274b7_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_recipie_d274b7_idx ON public.notifications_emaillog USING btree (recipient, status);


--
-- Name: notificatio_recipie_e285de_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_recipie_e285de_idx ON public.notifications_notification USING btree (recipient_id, status);


--
-- Name: notificatio_status_18a272_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_status_18a272_idx ON public.notifications_emaillog USING btree (status);


--
-- Name: notificatio_status_c384cf_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notificatio_status_c384cf_idx ON public.notifications_notification USING btree (status, notification_type);


--
-- Name: notifications_emaillog_notification_id_38606bb7; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_emaillog_notification_id_38606bb7 ON public.notifications_emaillog USING btree (notification_id);


--
-- Name: notifications_notification_content_type_id_74ab3a2c; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_notification_content_type_id_74ab3a2c ON public.notifications_notification USING btree (content_type_id);


--
-- Name: notifications_notification_recipient_id_d055f3f0; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_notification_recipient_id_d055f3f0 ON public.notifications_notification USING btree (recipient_id);


--
-- Name: notifications_notification_template_id_4027a99c; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_notification_template_id_4027a99c ON public.notifications_notification USING btree (template_id);


--
-- Name: notifications_notificationtemplate_created_by_id_6cc57002; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_notificationtemplate_created_by_id_6cc57002 ON public.notifications_notificationtemplate USING btree (created_by_id);


--
-- Name: notifications_notificationtemplate_name_427721ce_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX notifications_notificationtemplate_name_427721ce_like ON public.notifications_notificationtemplate USING btree (name varchar_pattern_ops);


--
-- Name: profiles_pr_client__6f8776_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_pr_client__6f8776_idx ON public.profiles_profile USING btree (client_id);


--
-- Name: profiles_pr_created_86c7cf_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_pr_created_86c7cf_idx ON public.profiles_profile USING btree (created_at DESC);


--
-- Name: profiles_pr_positio_107f52_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_pr_positio_107f52_idx ON public.profiles_profile USING btree (position_title);


--
-- Name: profiles_pr_status_2735dc_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_pr_status_2735dc_idx ON public.profiles_profile USING btree (status);


--
-- Name: profiles_profile_assigned_to_id_0a9d5d7a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profile_assigned_to_id_0a9d5d7a ON public.profiles_profile USING btree (assigned_to_id);


--
-- Name: profiles_profile_client_id_86bcf235; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profile_client_id_86bcf235 ON public.profiles_profile USING btree (client_id);


--
-- Name: profiles_profile_created_by_id_13e71bd0; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profile_created_by_id_13e71bd0 ON public.profiles_profile USING btree (created_by_id);


--
-- Name: profiles_profile_share_token_b2fcbda5_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profile_share_token_b2fcbda5_like ON public.profiles_profile USING btree (share_token varchar_pattern_ops);


--
-- Name: profiles_profiledocument_profile_id_ecfa255e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profiledocument_profile_id_ecfa255e ON public.profiles_profiledocument USING btree (profile_id);


--
-- Name: profiles_profiledocument_uploaded_by_id_f2353aa5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profiledocument_uploaded_by_id_f2353aa5 ON public.profiles_profiledocument USING btree (uploaded_by_id);


--
-- Name: profiles_profilestatushistory_changed_by_id_661a46f2; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profilestatushistory_changed_by_id_661a46f2 ON public.profiles_profilestatushistory USING btree (changed_by_id);


--
-- Name: profiles_profilestatushistory_profile_id_c571c2e1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX profiles_profilestatushistory_profile_id_c571c2e1 ON public.profiles_profilestatushistory USING btree (profile_id);


--
-- Name: accounts_user_groups accounts_user_groups_group_id_bd11a704_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_groups
    ADD CONSTRAINT accounts_user_groups_group_id_bd11a704_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_user_groups accounts_user_groups_user_id_52b62117_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_groups
    ADD CONSTRAINT accounts_user_groups_user_id_52b62117_fk_accounts_user_id FOREIGN KEY (user_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_user_user_permissions accounts_user_user_p_permission_id_113bb443_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_user_permissions
    ADD CONSTRAINT accounts_user_user_p_permission_id_113bb443_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_user_user_permissions accounts_user_user_p_user_id_e4f0a161_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_user_user_permissions
    ADD CONSTRAINT accounts_user_user_p_user_id_e4f0a161_fk_accounts_ FOREIGN KEY (user_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: accounts_useractivity accounts_useractivity_user_id_4dd2bb87_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.accounts_useractivity
    ADD CONSTRAINT accounts_useractivity_user_id_4dd2bb87_fk_accounts_user_id FOREIGN KEY (user_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_aianalysishistory ai_services_aianalys_candidate_id_32114389_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aianalysishistory
    ADD CONSTRAINT ai_services_aianalys_candidate_id_32114389_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_aianalysishistory ai_services_aianalys_created_by_id_c8fce608_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aianalysishistory
    ADD CONSTRAINT ai_services_aianalys_created_by_id_c8fce608_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_aianalysishistory ai_services_aianalys_profile_id_68304c8a_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aianalysishistory
    ADD CONSTRAINT ai_services_aianalys_profile_id_68304c8a_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_aiconfiguration ai_services_aiconfig_updated_by_id_9d3e232a_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aiconfiguration
    ADD CONSTRAINT ai_services_aiconfig_updated_by_id_9d3e232a_fk_accounts_ FOREIGN KEY (updated_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_ailog ai_services_ailog_candidate_id_204f0c92_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_ailog
    ADD CONSTRAINT ai_services_ailog_candidate_id_204f0c92_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_ailog ai_services_ailog_created_by_id_c7a0754b_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_ailog
    ADD CONSTRAINT ai_services_ailog_created_by_id_c7a0754b_fk_accounts_user_id FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_ailog ai_services_ailog_profile_id_9ca37259_fk_profiles_profile_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_ailog
    ADD CONSTRAINT ai_services_ailog_profile_id_9ca37259_fk_profiles_profile_id FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_aiprompttemplate ai_services_aiprompt_created_by_id_6bb3bf04_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_aiprompttemplate
    ADD CONSTRAINT ai_services_aiprompt_created_by_id_6bb3bf04_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_candidateprofilematching ai_services_candidat_candidate_id_0a722bba_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_candidateprofilematching
    ADD CONSTRAINT ai_services_candidat_candidate_id_0a722bba_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_candidateprofilematching ai_services_candidat_created_by_id_b20427b1_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_candidateprofilematching
    ADD CONSTRAINT ai_services_candidat_created_by_id_b20427b1_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_candidateprofilematching ai_services_candidat_profile_id_15b8c406_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_candidateprofilematching
    ADD CONSTRAINT ai_services_candidat_profile_id_15b8c406_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_cvanalysis ai_services_cvanalys_candidate_id_79282286_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_cvanalysis
    ADD CONSTRAINT ai_services_cvanalys_candidate_id_79282286_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_cvanalysis ai_services_cvanalys_created_by_id_825971b2_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_cvanalysis
    ADD CONSTRAINT ai_services_cvanalys_created_by_id_825971b2_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_profilegeneration ai_services_profileg_created_by_id_7b54ba17_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_profilegeneration
    ADD CONSTRAINT ai_services_profileg_created_by_id_7b54ba17_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ai_services_profilegeneration ai_services_profileg_profile_id_876cd86e_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_services_profilegeneration
    ADD CONSTRAINT ai_services_profileg_profile_id_876cd86e_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissio_permission_id_84c5c92e_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissions_group_id_b120cbf9_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_b120cbf9_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_permission auth_permission_content_type_id_2f476e4b_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_2f476e4b_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidate candidates_candidate_assigned_to_id_26305a96_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidate
    ADD CONSTRAINT candidates_candidate_assigned_to_id_26305a96_fk_accounts_ FOREIGN KEY (assigned_to_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidatenote candidates_candidate_candidate_id_26e6c7d0_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatenote
    ADD CONSTRAINT candidates_candidate_candidate_id_26e6c7d0_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidatestatushistory candidates_candidate_candidate_id_674444ad_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatestatushistory
    ADD CONSTRAINT candidates_candidate_candidate_id_674444ad_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidatedocument candidates_candidate_candidate_id_6a02b421_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatedocument
    ADD CONSTRAINT candidates_candidate_candidate_id_6a02b421_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidateprofile candidates_candidate_candidate_id_f62c56b2_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidateprofile
    ADD CONSTRAINT candidates_candidate_candidate_id_f62c56b2_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidatestatushistory candidates_candidate_changed_by_id_875e918f_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatestatushistory
    ADD CONSTRAINT candidates_candidate_changed_by_id_875e918f_fk_accounts_ FOREIGN KEY (changed_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidate candidates_candidate_created_by_id_6646b89f_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidate
    ADD CONSTRAINT candidates_candidate_created_by_id_6646b89f_fk_accounts_user_id FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidatenote candidates_candidate_created_by_id_824ee4b7_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatenote
    ADD CONSTRAINT candidates_candidate_created_by_id_824ee4b7_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidateprofile candidates_candidate_profile_id_dced7f64_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidateprofile
    ADD CONSTRAINT candidates_candidate_profile_id_dced7f64_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: candidates_candidatedocument candidates_candidate_uploaded_by_id_c1694b33_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.candidates_candidatedocument
    ADD CONSTRAINT candidates_candidate_uploaded_by_id_c1694b33_fk_accounts_ FOREIGN KEY (uploaded_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: clients_client clients_client_assigned_to_id_c92fc76e_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_client
    ADD CONSTRAINT clients_client_assigned_to_id_c92fc76e_fk_accounts_user_id FOREIGN KEY (assigned_to_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: clients_client clients_client_created_by_id_c8f840e4_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_client
    ADD CONSTRAINT clients_client_created_by_id_c8f840e4_fk_accounts_user_id FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: clients_contactperson clients_contactperson_client_id_202b5343_fk_clients_client_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_contactperson
    ADD CONSTRAINT clients_contactperson_client_id_202b5343_fk_clients_client_id FOREIGN KEY (client_id) REFERENCES public.clients_client(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: clients_sharedlink clients_sharedlink_client_id_99160dde_fk_clients_client_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_sharedlink
    ADD CONSTRAINT clients_sharedlink_client_id_99160dde_fk_clients_client_id FOREIGN KEY (client_id) REFERENCES public.clients_client(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: clients_sharedlink clients_sharedlink_created_by_id_064ae660_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clients_sharedlink
    ADD CONSTRAINT clients_sharedlink_created_by_id_064ae660_fk_accounts_user_id FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_admin_log django_admin_log_content_type_id_c4bce8eb_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_content_type_id_c4bce8eb_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_admin_log django_admin_log_user_id_c564eba6_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_user_id_c564eba6_fk_accounts_user_id FOREIGN KEY (user_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_clocked_id_47a69f82_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_clocked_id_47a69f82_fk_django_ce FOREIGN KEY (clocked_id) REFERENCES public.django_celery_beat_clockedschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_crontab_id_d3cba168_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_crontab_id_d3cba168_fk_django_ce FOREIGN KEY (crontab_id) REFERENCES public.django_celery_beat_crontabschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_interval_id_a8ca27da_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_interval_id_a8ca27da_fk_django_ce FOREIGN KEY (interval_id) REFERENCES public.django_celery_beat_intervalschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_solar_id_a87ce72c_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_solar_id_a87ce72c_fk_django_ce FOREIGN KEY (solar_id) REFERENCES public.django_celery_beat_solarschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_documentlog documents_documentlo_document_id_9401ca14_fk_documents; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentlog
    ADD CONSTRAINT documents_documentlo_document_id_9401ca14_fk_documents FOREIGN KEY (document_id) REFERENCES public.documents_generateddocument(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_documentlog documents_documentlog_user_id_aab1c269_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentlog
    ADD CONSTRAINT documents_documentlog_user_id_aab1c269_fk_accounts_user_id FOREIGN KEY (user_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_documentsharelink documents_documentsh_candidate_id_1c0f0563_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentsharelink
    ADD CONSTRAINT documents_documentsh_candidate_id_1c0f0563_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_documentsharelink documents_documentsh_created_by_id_f55d9d85_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documentsharelink
    ADD CONSTRAINT documents_documentsh_created_by_id_f55d9d85_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_documenttemplate documents_documentte_created_by_id_fce09d26_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_documenttemplate
    ADD CONSTRAINT documents_documentte_created_by_id_fce09d26_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_generateddocument documents_generatedd_candidate_id_7391b3da_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_generateddocument
    ADD CONSTRAINT documents_generatedd_candidate_id_7391b3da_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_generateddocument documents_generatedd_generated_by_id_694e5b24_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_generateddocument
    ADD CONSTRAINT documents_generatedd_generated_by_id_694e5b24_fk_accounts_ FOREIGN KEY (generated_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_generateddocument documents_generatedd_parent_document_id_79b21f36_fk_documents; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_generateddocument
    ADD CONSTRAINT documents_generatedd_parent_document_id_79b21f36_fk_documents FOREIGN KEY (parent_document_id) REFERENCES public.documents_generateddocument(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_generateddocument documents_generatedd_profile_id_8f05cb1a_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_generateddocument
    ADD CONSTRAINT documents_generatedd_profile_id_8f05cb1a_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: documents_generateddocument documents_generatedd_template_id_2929174a_fk_documents; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.documents_generateddocument
    ADD CONSTRAINT documents_generatedd_template_id_2929174a_fk_documents FOREIGN KEY (template_id) REFERENCES public.documents_documenttemplate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_candidateevaluation evaluations_candidat_assigned_by_id_6ba8153a_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_candidateevaluation
    ADD CONSTRAINT evaluations_candidat_assigned_by_id_6ba8153a_fk_accounts_ FOREIGN KEY (assigned_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_candidateevaluation evaluations_candidat_candidate_id_1240d93f_fk_candidate; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_candidateevaluation
    ADD CONSTRAINT evaluations_candidat_candidate_id_1240d93f_fk_candidate FOREIGN KEY (candidate_id) REFERENCES public.candidates_candidate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_candidateevaluation evaluations_candidat_reviewed_by_id_f228a9f2_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_candidateevaluation
    ADD CONSTRAINT evaluations_candidat_reviewed_by_id_f228a9f2_fk_accounts_ FOREIGN KEY (reviewed_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_candidateevaluation evaluations_candidat_template_id_a5eecbd4_fk_evaluatio; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_candidateevaluation
    ADD CONSTRAINT evaluations_candidat_template_id_a5eecbd4_fk_evaluatio FOREIGN KEY (template_id) REFERENCES public.evaluations_evaluationtemplate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_evaluationtemplate evaluations_evaluati_created_by_id_7bb91c05_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationtemplate
    ADD CONSTRAINT evaluations_evaluati_created_by_id_7bb91c05_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_evaluationcomment evaluations_evaluati_evaluation_id_0f9d5c40_fk_evaluatio; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationcomment
    ADD CONSTRAINT evaluations_evaluati_evaluation_id_0f9d5c40_fk_evaluatio FOREIGN KEY (evaluation_id) REFERENCES public.evaluations_candidateevaluation(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_evaluationanswer evaluations_evaluati_evaluation_id_e69cdf5c_fk_evaluatio; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationanswer
    ADD CONSTRAINT evaluations_evaluati_evaluation_id_e69cdf5c_fk_evaluatio FOREIGN KEY (evaluation_id) REFERENCES public.evaluations_candidateevaluation(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_evaluationtemplate evaluations_evaluati_profile_id_25542dbb_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationtemplate
    ADD CONSTRAINT evaluations_evaluati_profile_id_25542dbb_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_evaluationanswer evaluations_evaluati_question_id_de33675f_fk_evaluatio; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationanswer
    ADD CONSTRAINT evaluations_evaluati_question_id_de33675f_fk_evaluatio FOREIGN KEY (question_id) REFERENCES public.evaluations_evaluationquestion(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_evaluationquestion evaluations_evaluati_template_id_657e2982_fk_evaluatio; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationquestion
    ADD CONSTRAINT evaluations_evaluati_template_id_657e2982_fk_evaluatio FOREIGN KEY (template_id) REFERENCES public.evaluations_evaluationtemplate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: evaluations_evaluationcomment evaluations_evaluati_user_id_dd59b72e_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.evaluations_evaluationcomment
    ADD CONSTRAINT evaluations_evaluati_user_id_dd59b72e_fk_accounts_ FOREIGN KEY (user_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: notifications_emaillog notifications_emaill_notification_id_38606bb7_fk_notificat; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_emaillog
    ADD CONSTRAINT notifications_emaill_notification_id_38606bb7_fk_notificat FOREIGN KEY (notification_id) REFERENCES public.notifications_notification(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: notifications_notification notifications_notifi_content_type_id_74ab3a2c_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notification
    ADD CONSTRAINT notifications_notifi_content_type_id_74ab3a2c_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: notifications_notificationtemplate notifications_notifi_created_by_id_6cc57002_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notificationtemplate
    ADD CONSTRAINT notifications_notifi_created_by_id_6cc57002_fk_accounts_ FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: notifications_notification notifications_notifi_recipient_id_d055f3f0_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notification
    ADD CONSTRAINT notifications_notifi_recipient_id_d055f3f0_fk_accounts_ FOREIGN KEY (recipient_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: notifications_notification notifications_notifi_template_id_4027a99c_fk_notificat; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notification
    ADD CONSTRAINT notifications_notifi_template_id_4027a99c_fk_notificat FOREIGN KEY (template_id) REFERENCES public.notifications_notificationtemplate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: notifications_notificationpreference notifications_notifi_user_id_7cfb3d3a_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.notifications_notificationpreference
    ADD CONSTRAINT notifications_notifi_user_id_7cfb3d3a_fk_accounts_ FOREIGN KEY (user_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: profiles_profile profiles_profile_assigned_to_id_0a9d5d7a_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profile
    ADD CONSTRAINT profiles_profile_assigned_to_id_0a9d5d7a_fk_accounts_user_id FOREIGN KEY (assigned_to_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: profiles_profile profiles_profile_client_id_86bcf235_fk_clients_client_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profile
    ADD CONSTRAINT profiles_profile_client_id_86bcf235_fk_clients_client_id FOREIGN KEY (client_id) REFERENCES public.clients_client(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: profiles_profile profiles_profile_created_by_id_13e71bd0_fk_accounts_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profile
    ADD CONSTRAINT profiles_profile_created_by_id_13e71bd0_fk_accounts_user_id FOREIGN KEY (created_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: profiles_profiledocument profiles_profiledocu_profile_id_ecfa255e_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profiledocument
    ADD CONSTRAINT profiles_profiledocu_profile_id_ecfa255e_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: profiles_profiledocument profiles_profiledocu_uploaded_by_id_f2353aa5_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profiledocument
    ADD CONSTRAINT profiles_profiledocu_uploaded_by_id_f2353aa5_fk_accounts_ FOREIGN KEY (uploaded_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: profiles_profilestatushistory profiles_profilestat_changed_by_id_661a46f2_fk_accounts_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profilestatushistory
    ADD CONSTRAINT profiles_profilestat_changed_by_id_661a46f2_fk_accounts_ FOREIGN KEY (changed_by_id) REFERENCES public.accounts_user(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: profiles_profilestatushistory profiles_profilestat_profile_id_c571c2e1_fk_profiles_; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.profiles_profilestatushistory
    ADD CONSTRAINT profiles_profilestat_profile_id_c571c2e1_fk_profiles_ FOREIGN KEY (profile_id) REFERENCES public.profiles_profile(id) DEFERRABLE INITIALLY DEFERRED;


--
-- PostgreSQL database dump complete
--

\unrestrict HBzS69UuWpPgiETnkvfQeS93FcMr0DJb6ly7OttHgikF2OqhyICuHxOAhzcxJwy

