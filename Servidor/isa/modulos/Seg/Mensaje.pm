#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	Mensaje
# Ubicación:		Seg
# Descripción: 		Muestra la pantalla base del sistema
# Version:		1.00
# Fecha de Release:	06 de Mayo de 2006
# Autor:		Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción Método Constructor
#				Parámetros:	(Ninguno)
#				Retorna:	Referencia al Objeto.
#
#	template:	Descripción: Asigna o Retorna el Template dónde se displaya 
#							 el mensaje.
#				Parámetros:	1- Opcional) Ruta del Template a asignar.	
#				Retorna:	Ruta del Parámetro asignado o 'DEFAULT'
#							'DEFAULT' Indica que se creará una pantalla HTML
#							on the fly.
#
#	titulo:		Descripción: Asigna o Retorna el Título de la pantalla dónde 
#							 se displayará el error.
#				Parámetros:	1- Opcional) String con el título a asignar.	
#				Retorna:	String asignado o texto default del título
#
#	cuerpo:		Descripción: Asigna o Retorna el Texto detallado con el error
#				Parámetros:	1- Opcional) String con el texto a asignar.	
#				Retorna:	String asignado o texto default del detalle
#
#	headerhtml:	Descripción: Define si el método  mostrar, displaya 
#							 el Header HTML Defautl.
#				Parámetros:	1- Opcional) 1 - Displaya Header.
#										 0 - No Displaya Header.
#										 El valor default es 1
#				Retorna:	Estado Actual
#
#	salir:		Descripción: Define si el método  mostrar, sale (exit) luego
#							 de mostrar la pantalla de error.
#				Parámetros:	1- Opcional) 1 - Sale.
#										 0 - No Sale.
#										 El valor default es 1
#				Retorna:	Estado Actual
#
#	mostrar		Descripción: Displaya el Error.
#				Parámetros:	(Ninguno)
#				Retorna:	(Nada)
#-----------------------------------------------------------------------------
package Seg::Mensaje;

use strict;

use Seg::Config;
use Seg::Preferencias;
use Seg::Programa;

sub new {
	my $class= shift;
	my $conexion= shift;
	
	my $object = {};

	bless $object, $class;
	
	$object->{'CONEXION'}=$conexion;
	$object->{'TEMPLATE'}='DEFAULT';
	$object->{'USUARIO'}='';
	$object->{'MENU'}='';
	$object->{'TITULO'}='';
	$object->{'CUERPO'}='';
	$object->{'JAVASCRIPTS'}='';
	$object->{'ONLOAD'}='';
	$object->{'VARIABLES'}=0;
	$object->{'HEADERHTML'}=1;
	$object->{'SALIR'}=1;
	
	return  $object;
}

sub settemplate {
	my $object = shift;
	$object->{'TEMPLATE'} = shift;
		
	return  $object->{'TEMPLATE'};
}

sub gettemplate {
	my $object = shift;
		
	return  $object->{'TEMPLATE'};
}

sub setusuario {
	my $object = shift;
	$object->{'USUARIO'} = shift;
		
	return  $object->{'USUARIO'};
}

sub getusuario {
	my $object = shift;
		
	return  $object->{'USUARIO'};
}

sub settitulo {
	my $object = shift;
	$object->{'TITULO'} = shift;
		
	return  $object->{'TITULO'};
}

sub gettitulo {
	my $object = shift;
		
	return  $object->{'TITULO'};
}

sub setcuerpo {
	my $object = shift;
	$object->{'CUERPO'} = shift;
		
	return  $object->{'CUERPO'};
}

sub getcuerpo {
	my $object = shift;
		
	return  $object->{'CUERPO'};
}

sub setheaderhtml {
	my $object = shift;
	$object->{'HEADERHTML'} = shift;
		
	return  $object->{'HEADERHTML'};
}

sub getheaderhtml {
	my $object = shift;
		
	return  $object->{'HEADERHTML'};
}

sub setsalir {
	my $object = shift;
	$object->{'SALIR'} = shift;
		
	return  $object->{'SALIR'};
}

sub getsalir {
	my $object = shift;
		
	return  $object->{'SALIR'};
}

sub setonload {
	my $object = shift;
	$object->{'ONLOAD'} = shift;
		
	return  $object->{'ONLOAD'};
}

sub getonload {
	my $object = shift;
		
	return  $object->{'ONLOAD'};
}

sub setjavascripts {
	my $object = shift;
	$object->{'JAVASCRIPTS'} = shift;
		
	return  $object->{'JAVASCRIPTS'};
}

sub getjavascripts {
	my $object = shift;
		
	return  $object->{'JAVASCRIPTS'};
}

sub mostrar{
	my $object = shift;

	my $detalle=$object->getcuerpo();
	my $titulo=$object->gettitulo();
	my $usuarioobj=$object->getusuario();
	my $onload=$object->getonload();
	my $javascripts=$object->getjavascripts();
	
	my $usuario;

	if ($usuarioobj eq "")
		{$usuario='Invitado';}
	else
		{$usuario=$usuarioobj->getcampo('nombre');}
		
	my $menu=$object->armomenu();
	my $historicos=$object->armohistoricos();
	
	if ($object->getheaderhtml())
		{print "Content-type: text/html\n\n";}

	my $ruta=$object->gettemplate();
	
	if (($ruta ne 'HTML') && (($ruta eq 'DEFAULT') || (not (-e $ruta))))
		{
			if (($Seg::Config::templatebase) && (( -f ($Seg::Config::templatebase))))
		 		{$ruta = $Seg::Config::templatebase;}
		 	else
		 		{$ruta = "HTML";}
		}

	$Std::Config::debugging_digikol->ShowOnDebug('Ruta: ' . $ruta . '<br>');

	if ($ruta eq "HTML")
		{
			print "<HTML><BODY>\n";
			print "<h3>$object->{'TITULO'}<h3>\n";
			print "$detalle\n";
			print "</BODY></HTML>\n";
		}
	else
		{
			open(FILEERROR, "<$ruta") or die "Imposible abrir: $ruta" ;
			my @LINEASERROR = <FILEERROR>;
			close(FILEERROR);

			my $tagusuario=$Std::Config::parsingstring;
			$tagusuario =~ s/TAG/usuario/ig;
		
			my $tagmenu=$Std::Config::parsingstring;
			$tagmenu =~ s/TAG/menu/ig;
		
			my $tagtitulo=$Std::Config::parsingstring;
			$tagtitulo =~ s/TAG/titulo/ig;
			
			my $tagcuerpo=$Std::Config::parsingstring;
			$tagcuerpo =~ s/TAG/cuerpo/ig;
		
			my $taghistoricos=$Std::Config::parsingstring;
			$taghistoricos =~ s/TAG/historicos/ig;		
				
			my $tagonload=$Std::Config::parsingstring;
			$tagonload =~ s/TAG/onload/ig;

			my $tagjavascripts=$Std::Config::parsingstring;
			$tagjavascripts =~ s/TAG/javascripts/ig;

			my $taghojadeestilos=$Std::Config::parsingstring;
			$taghojadeestilos =~ s/TAG/hojadeestilos/ig;
		
			foreach my $linea (@LINEASERROR)
				{					
					$linea =~ s/$tagmenu/$menu/ig;
					$linea =~ s/$taghistoricos/$historicos/ig;
					$linea =~ s/$tagusuario/$usuario/ig;
					$linea =~ s/$tagtitulo/$titulo/ig;
					$linea =~ s/$tagcuerpo/$detalle/ig;
					$linea =~ s/$tagonload/$onload/ig;
					$linea =~ s/$tagjavascripts/$javascripts/ig;
					$linea =~ s/$taghojadeestilos/$Std::Theme::hojacssdefault/ig;
			
					print $linea;
				}
	}			
	
	if ($object->getsalir())
		{exit 0;}
}

sub armomenu{
	my $object		= shift;

	my $usuarioobj=$object->getusuario();

	my $txt_menu="";

	my $templategrupomenu = Std::Template->new();	
	$templategrupomenu->setruta($Seg::Config::grupomenu);
	$templategrupomenu->setheaderhtml(0);
	$templategrupomenu->setimprime(0);
	my $txt_grupo = $templategrupomenu->parsear();

	my $templateitemmenu = Std::Template->new();	
	$templateitemmenu->setruta($Seg::Config::itemmenu);
	$templateitemmenu->setheaderhtml(0);
	$templateitemmenu->setimprime(0);
	my $txt_item = $templateitemmenu->parsear();

	if ($usuarioobj eq "")
		{
		my $templateheadermenu = Std::Template->new();	
		$templateheadermenu->setruta($Seg::Config::headermenudefault);
		$templateheadermenu->setheaderhtml(0);
		$templateheadermenu->setimprime(0);
		$txt_menu .= $templateheadermenu->parsear();
		}
	else
		{
		my $templateheadermenu = Std::Template->new();	
		$templateheadermenu->setruta($Seg::Config::headermenu);
		$templateheadermenu->setheaderhtml(0);
		$templateheadermenu->setimprime(0);
		$txt_menu .= $templateheadermenu->parsear();
	
		my $queryaux="";	
		my $usuarioaux=$usuarioobj->getcampo('id_usuario');
	
		
		#### Comienzo proceso ... Armo menú de Módulos en el Perfil
	
		$queryaux  = "SELECT DISTINCT seg_modulos.cod_modulo, seg_modulos.desc_modulo";
		$queryaux .= " FROM seg_gruposusuarios, seg_programas, seg_permisos, seg_modulos";
		$queryaux .= " WHERE cod_usuario = '$usuarioaux' ";
		$queryaux .= "   AND seg_gruposusuarios.cod_grupo =  seg_permisos.cod_grupo ";
		$queryaux .= "   AND seg_permisos.cod_programa = seg_programas.cod_programa ";
		$queryaux .= "   AND seg_programas.cod_modulo = seg_modulos.cod_modulo";
		$queryaux .= " ORDER BY desc_modulo";

		my $querymodulos	= Std::Query->new($object->{'CONEXION'});
		$querymodulos->querymultiple($queryaux);
		my $lista_modulos=$querymodulos->getfilas();
	
		my $tagtexto	=$Std::Config::parsingstring;
		$tagtexto		=~ s/TAG/texto/ig;
	
		my $tagenlace	=$Std::Config::parsingstring;
		$tagenlace		=~ s/TAG/enlace/ig;
	
		my $txt_modulos="";
		for (my $tindice=0; $tindice<=$querymodulos->getcantfilas() - 1; $tindice++) {
		
			my $texto_auxiliar=$lista_modulos->[$tindice]->{'desc_modulo'};
			my $enlace_auxiliar="show-menu=" . $lista_modulos->[$tindice]->{'cod_modulo'};
	
			my $txt_linea = $txt_item;
			$txt_linea =~ s/$tagtexto/$texto_auxiliar/ig;
			$txt_linea =~ s/$tagenlace/$enlace_auxiliar/ig;
			$txt_modulos .= $txt_linea;
		}
	
		my $tagnombremenu	= $Std::Config::parsingstring;
		$tagnombremenu		=~ s/TAG/nombremenu/ig;
	
		my $taglistaitems	=$Std::Config::parsingstring;
		$taglistaitems		=~ s/TAG/listaitems/ig;
	
		my $txt_linea = $txt_grupo;
		$txt_linea =~ s/$tagnombremenu/programas/ig;
		$txt_linea =~ s/$taglistaitems/$txt_modulos/ig;
	
		$txt_menu .= $txt_linea;
	
		
		#### Armo menú de Tipos de Programa para cada Modulo
	
		for (my $tindicemodulos=0; $tindicemodulos<=$querymodulos->getcantfilas() - 1; $tindicemodulos++) {
		
			my $modulo=$lista_modulos->[$tindicemodulos]->{'cod_modulo'};
	
			$queryaux  = "SELECT DISTINCT seg_tiposprogramas.cod_tipo_programa, seg_tiposprogramas.desc_tipo_programa ";
			$queryaux .= " FROM seg_gruposusuarios, seg_programas, seg_permisos, seg_tiposprogramas ";
			$queryaux .= " WHERE cod_usuario = '$usuarioaux' ";
			$queryaux .= "   AND cod_modulo = '$modulo' ";
			$queryaux .= "   AND seg_gruposusuarios.cod_grupo =  seg_permisos.cod_grupo ";
			$queryaux .= "   AND seg_permisos.cod_programa = seg_programas.cod_programa ";
			$queryaux .= "   AND seg_programas.cod_tipo_programa= seg_tiposprogramas.cod_tipo_programa";
			$queryaux .= " ORDER BY desc_tipo_programa";
		
			my $querytipos = Std::Query->new($object->{'CONEXION'});
			$querytipos->querymultiple($queryaux);
			my $lista_tipos=$querytipos->getfilas();
		
			my $txt_tipos="";
			for (my $tindicetipos=0; $tindicetipos<=$querytipos->getcantfilas() - 1; $tindicetipos++) {
				my $texto_auxiliar=$lista_tipos->[$tindicetipos]->{'desc_tipo_programa'};
				my $enlace_auxiliar="show-menu=" . $modulo . '-' . $lista_tipos->[$tindicetipos]->{'cod_tipo_programa'};
		
				my $txt_linea = $txt_item;
				$txt_linea =~ s/$tagtexto/$texto_auxiliar/ig;
				$txt_linea =~ s/$tagenlace/$enlace_auxiliar/ig;
				$txt_tipos .= $txt_linea;
			}
		
			my $txt_linea = $txt_grupo;
			$txt_linea =~ s/$tagnombremenu/$modulo/ig;
			$txt_linea =~ s/$taglistaitems/$txt_tipos/ig;
		
			$txt_menu .= $txt_linea;
	
			#### Armo menú de Programas para cada Tipo de Programa / Modulo
		
			for (my $tindicetipos=0; $tindicetipos<=$querytipos->getcantfilas() - 1; $tindicetipos++) {
			
				my $tipo=$lista_tipos->[$tindicetipos]->{'cod_tipo_programa'};
		
				$queryaux  = "SELECT DISTINCT seg_programas.*";
				$queryaux .= " FROM seg_gruposusuarios, seg_programas, seg_permisos";
				$queryaux .= " WHERE cod_usuario = '$usuarioaux' ";
				$queryaux .= "   AND cod_modulo = '$modulo' ";
				$queryaux .= "   AND cod_tipo_programa = '$tipo' ";
				$queryaux .= "   AND seg_gruposusuarios.cod_grupo =  seg_permisos.cod_grupo ";
				$queryaux .= "   AND seg_permisos.cod_programa = seg_programas.cod_programa ";
				$queryaux .= " ORDER BY desc_programa";
			
				my $queryprogramas = Std::Query->new($object->{'CONEXION'});
				$queryprogramas->querymultiple($queryaux);
				my $lista_programas=$queryprogramas->getfilas();
			
				my $txt_programas="";
				for (my $tindiceprogramas=0; $tindiceprogramas<=$queryprogramas->getcantfilas() - 1; $tindiceprogramas++) {
					my $texto_auxiliar=$lista_programas->[$tindiceprogramas]->{'desc_programa'};
					my $enlace_auxiliar;
		
					if ($lista_programas->[$tindiceprogramas]->{'cod_tipo_programa'} eq "htm")
						{$enlace_auxiliar .= "$lista_programas->[$tindiceprogramas]{'url'}";}
			  		else
						{$enlace_auxiliar .= $Std::Config::urlcgibin . $lista_programas->[$tindiceprogramas]{'url'};}
			
					my $txt_linea = $txt_item;
					$txt_linea =~ s/$tagtexto/$texto_auxiliar/ig;
					$txt_linea =~ s/$tagenlace/$enlace_auxiliar/ig;
					$txt_programas .= $txt_linea;
				}
			
				my $txt_linea = $txt_grupo;
				$txt_linea =~ s/$tagnombremenu/$modulo-$tipo/ig;
				$txt_linea =~ s/$taglistaitems/$txt_programas/ig;
			
				$txt_menu .= $txt_linea;
			}
	
		  }

		}
		
	my $templatefootermenu = Std::Template->new();	
	$templatefootermenu->setruta($Seg::Config::footermenu);
	$templatefootermenu->setheaderhtml(0);
	$templatefootermenu->setimprime(0);
	$txt_menu .= $templatefootermenu->parsear();

	return $txt_menu;
}

sub armohistoricos{
	my $object		= shift;

	my $usuarioobj=$object->getusuario();

	my $txt_directos="";
	my $txt_historicos="";

	if ($usuarioobj ne "")
		{
		
		my $usuarioaux=$usuarioobj->getcampo('id_usuario');

		my $preferencias = Seg::Preferencias->new($object->{'CONEXION'}, $usuarioaux);

		my $item_directos="";
		
		for (my $tindice=1; $tindice<= 5; $tindice++) {
			my $directoactual = 'directo' . $tindice;	
			if ($preferencias->getcampo($directoactual) ne "")
				{	
				 my $programa = Seg::Programa->new($object->{'CONEXION'},$preferencias->getcampo($directoactual));
	
				my $enlace_auxiliar;
				my $target_auxiliar;
				
				if ($programa->getcampo('cod_tipo_programa') eq "htm")
					{
					 $enlace_auxiliar= $programa->getcampo('url');
					 $target_auxiliar=" target=\"_blank\"";				
					}
		  		else
					{
					 $enlace_auxiliar= $Std::Config::urlcgibin . $programa->getcampo('url');
					 $target_auxiliar="";
					}
	
				$item_directos.="<li class=\"textohistoricos\"><a href=\"" . $enlace_auxiliar . "\" class=\"textohistoricos\"" . $target_auxiliar . ">" . $programa->getcampo('desc_programa') . "</a><br></li>";
				}
		}

		if ($item_directos ne "")
			{
			    $txt_directos.="<table width=\"100%\"  border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
			    $txt_directos.="<tr><td class=\"celdatituloizquierda\">Accesos Directos</td></tr>\n";
			    $txt_directos.="<tr><td>\n";
			    $txt_directos.="<div align=\"left\"><ul>";
			
				$txt_directos.=$item_directos;
		
			    $txt_directos.="</ul></div>";
			    $txt_directos.="</td></tr></table>\n";
			}

		#### Comienzo proceso ... Armo menú de Accesos Historicos
	
		my $queryaux  = "SELECT * ";
		$queryaux .= " FROM seg_historial, seg_programas";
		$queryaux .= " WHERE id_usuario = '$usuarioaux' ";
		$queryaux .= "   AND seg_historial.cod_programa = seg_programas.cod_programa ";
		$queryaux .= " ORDER BY sse_ult_acceso DESC";

		my $queryhistoricos	= Std::Query->new($object->{'CONEXION'});
		$queryhistoricos->querymultiple($queryaux);
		my $lista_historicos=$queryhistoricos->getfilas();

	    $txt_historicos.="<table width=\"100%\"  border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
	    $txt_historicos.="<tr><td class=\"celdatituloizquierda\">Accesos Recientes</td></tr>\n";
	    $txt_historicos.="<tr><td>\n";

	    $txt_historicos.="<div align=\"left\"><ul>";
		
		for (my $tindice=0; $tindice<=$queryhistoricos->getcantfilas() - 1; $tindice++) {
			
			my $enlace_auxiliar;
			my $target_auxiliar;
			
			if ($lista_historicos->[$tindice]->{'cod_tipo_programa'} eq "htm")
				{
				 $enlace_auxiliar= $lista_historicos->[$tindice]{'url'};
				 $target_auxiliar=" target=\"_blank\"";				
				}
	  		else
				{
				 $enlace_auxiliar= $Std::Config::urlcgibin . $lista_historicos->[$tindice]{'url'};
				 $target_auxiliar="";
				}

			$txt_historicos.="<li class=\"textohistoricos\"><a href=\"" . $enlace_auxiliar . "\" class=\"textohistoricos\"" . $target_auxiliar . ">" . $lista_historicos->[$tindice]->{'desc_programa'} . "</a><br></li>";
		}

	    $txt_historicos.="</ul></div>";
	    $txt_historicos.="</td></tr></table>\n";
	
	}

	my $retorna = $txt_directos . $txt_historicos;
	
	return $retorna;
}

1;
