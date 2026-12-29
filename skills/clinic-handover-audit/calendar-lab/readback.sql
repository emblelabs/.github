SELECT id, name, user_id, start, stop,
       count(*) OVER (PARTITION BY user_id, start) AS same_start,
       count(*) OVER (PARTITION BY split_part(name, '/', 2)) AS same_call,
       (SELECT count(*) FROM calendar_attendee) AS attendees,
       (SELECT count(*) FROM mail_mail) AS queued_mail
FROM calendar_event ORDER BY id;
