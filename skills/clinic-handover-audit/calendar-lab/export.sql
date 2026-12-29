SELECT split_part(name, '/', 1) AS event, split_part(name, '/', 2) AS "call",
       to_char(start, 'HH24:MI') AS start
FROM calendar_event ORDER BY id;
