#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Usuarios_Web
# Ubicación:		Cmp
# Descripción: 		Administra usuarios de la Web de Proveedores
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Cmp::Usuarios_Web;
use strict;

use Std::Config;
use Cmp::Config;
use Spreadsheet::WriteExcel;
use REST::Client;
use JSON;
use MIME::QuotedPrint;
use MIME::Base64;
use Data::Dumper;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_usuario_prov	= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_usuario_prov ne "") {
		$object->getDatosUsuariosWeb($id_usuario_prov);
	}
	else {
		$object->inicializoUsuariosWeb();
	}

	return $object;
}

sub getDatosUsuariosWeb {
	my $object		= shift;
	my $id_usuario_prov	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" 
				SELECT c.*
					FROM cmp_usuarios_prov c 
					WHERE id_usuario_prov = '" . $id_usuario_prov . "' 
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query -> ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_usuario_prov',	$query_rec->{'id_usuario_prov'} );
	$object->setProperty('id_sucursal',		$query_rec->{'id_sucursal'} );
	$object->setProperty('cod_provee', 	  	$query_rec->{'cod_provee'} );
	$object->setProperty('nombre', 			$query_rec->{'nombre'} );
	$object->setProperty('apellido', 		$query_rec->{'apellido'} );
	$object->setProperty('email_usuario',  	$query_rec->{'email_usuario'} );
	$object->setProperty('password',  		$query_rec->{'password'} );
	$object->setProperty('habilitado',  	$query_rec->{'habilitado'} );
	$object->setProperty('usuario_interno', $query_rec->{'usuario_interno'} );
	$object->setProperty('observaciones',  	$query_rec->{'observaciones'} );

	return 1;
}

sub inicializoUsuariosWeb{
	my $object = shift;

	$object->setProperty('id_usuario_prov',	'');
	$object->setProperty('id_sucursal',		'');
	$object->setProperty('cod_provee', 	  	'');
	$object->setProperty('nombre', 	  		'');
	$object->setProperty('apellido', 		'');
	$object->setProperty('email_usuario',  	'');
	$object->setProperty('password', 		'');
	$object->setProperty('habilitado', 	  	'');
	$object->setProperty('usuario_interno', '');
	$object->setProperty('observaciones',  	'');

	return 1;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}

sub listoUsuarios {
	my $object      	= shift;
	my $id_usuario_prov	= shift;
	my $id_sucursal		= shift;
	my $cod_provee		= shift;
	my $provee_nombre	= shift;
	my $nombre			= shift;
	my $apellido		= shift;
	my $email_usuario	= shift;

	my $queryst="";

	$queryst .= " SELECT *
					FROM cmp_empresas 
					WHERE id_sucursal = '" . $id_sucursal   . "' " ;

	my $query_empresa = Std::Query->new( $object->{'CONEXION'} );					
	my $reg_empresa = $query_empresa->queryrecord($queryst);

	#===========================================
	# ASIGNO TABLA DE PROVEEDORES DE LA SUCURSAL
	#===========================================	
	my $tabla_proveedores = $reg_empresa->{'empresa_base'} . ".dbo.CPA01 as proveedores"; 
	
	my $queryst="";

	$queryst.=" 
				SELECT c.id_usuario_prov,
					   c.id_sucursal,
					   e.empresa_nombre as empresa,
					   c.cod_provee,
					   proveedores.NOM_PROVEE,
					   c.nombre, 
					   c.apellido, 
					   c.email_usuario,
					   c.habilitado,
					   c.usuario_interno
					FROM cmp_usuarios_prov c,
						 cmp_empresas e, " .
						 $tabla_proveedores . "
					WHERE c.id_sucursal = e.id_sucursal
					  AND c.cod_provee  COLLATE Latin1_General_BIN = proveedores.cod_provee COLLATE Latin1_General_BIN
			  ";
					  
	# Armo where con parametros
    if ($cod_provee  ne "") {
			$queryst.="  AND c.cod_provee like  '%" . $cod_provee   . "%' ";
	}
    if ($provee_nombre  ne "") {
			$queryst.="  AND proveedores.NOM_PROVEE like '%" . $provee_nombre   . "%' ";
	}
    if ($nombre  ne "") {
			$queryst.="  AND c.nombre like '%" . $nombre   . "%' ";
	}
    if ($apellido  ne "") {
			$queryst.="  AND c.apellido like '%" . $apellido   . "%' ";
	}
    if ($email_usuario  ne "") {
			$queryst.="  AND c.email_usuario like '%" . $email_usuario   . "%' ";
	}
    if ($id_sucursal  ne "") {
			$queryst.="  AND c.id_sucursal =   '" . $id_sucursal   . "' ";
	}
	if ($id_usuario_prov  ne "") {
			$queryst.="  AND c.id_usuario_prov =   '" . $id_usuario_prov   . "' ";
	}
	
	$queryst.=" 					   
				ORDER BY NOM_PROVEE, apellido, nombre ";	
				
	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
	my $queryusuariosweb	= Std::Query->new( $object->{'CONEXION'} );
	$queryusuariosweb->querymultiple($queryst);
	my $arreglousuarios	= $queryusuariosweb->getfilas();		   
	my $cantusuarios	= $queryusuariosweb->getcantfilas();
	my $usuarioaux  = "";

	my $listado_html	="";

	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";

	#==== Header de la Columna ID
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','id_empresa');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','ID');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Empresa
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_empresa');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Empresa');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Code_Provee
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_code_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cod. Proveedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Provee_Nombre
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_provee_nombre');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nombre Proveedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Nombre
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nombre');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nombre');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Apellido
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_apellido');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Apellido');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Email
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_email');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Email');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	$listado_html .= "</tr>\n";
				
	for (my $x_usuarios=0; $x_usuarios<$cantusuarios; $x_usuarios++)
	 {

		$listado_html .= "<tr>\n";

		#==== Detalle ID usuario
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglousuarios->[$x_usuarios]{'id_ususario_prov'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
								
		#==== Detalle de la Columna Empresa
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','empresa_' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglousuarios->[$x_usuarios]{'empresa'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		#==== Cod Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cod_provee' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglousuarios->[$x_usuarios]{'cod_provee'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','prov_' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglousuarios->[$x_usuarios]{'NOM_PROVEE'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Nombre
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglousuarios->[$x_usuarios]{'nombre'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Apellido
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','apellido_' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglousuarios->[$x_usuarios]{'apellido'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Email
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','email_' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglousuarios->[$x_usuarios]{'email_usuario'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_usuarios);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$object->getBotoneraListado($arreglousuarios->[$x_usuarios]{'id_usuario_prov'}));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		$listado_html.="	</td>\n";
		$listado_html .= "</tr>\n";		
	  }

	$listado_html .= "</table>\n";
		
	my $retorno = ""; 
	if ($cantusuarios == 0)
		{$retorno = "No hay usuarios.";}
	else
		{$retorno = $listado_html;}

	return $retorno;
}

sub getBotoneraListado
{
	my $object 			= shift;
	my $id_usuario_prov 	= shift;

	my $txt_botonera="";
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	$tagimgview->setproperty('alt','Ver Imagen');
		
	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';
	$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
	$tagimgview->setproperty('atributos',$atributos);
			
	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	$linktag->setproperty('href',  $Cmp::Config::cgiabmusuariosweb . "?action=view&id_usuario_prov=" . $id_usuario_prov ) ;
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','view');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getBotonera() {
	my $object 		= shift;
	my $tipo 		= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Agregar
	my $tagimgalta 	= Std::HTMLObject->new();
	$tagimgalta->setproperty('tipo','img');
	$tagimgalta->setproperty('name','img_alta');
	$tagimgalta->setproperty('alt','Alta Usuario');

	### Seteo imagen para el boton Editar 
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Usuario');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el Usuario');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta de Usuarios');}
	else
		{$tagimgview->setproperty('alt','Ver Usuario');}

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar Usuario');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar El Usuario');

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgalta->setproperty('src',$Std::Theme::botonagregargde);
			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);			
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgalta->setproperty('src',$Std::Theme::botonagregar);
			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
		}

	$tagimgalta->setproperty('atributos',$atributos);
	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Alta
	if ($tipo eq "GRANDE")
		{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkalta');
			$linktag->setproperty('href', $Cmp::Config::cgiabmusuariosweb . "?action=inicio");
			$linktag->setproperty('content',$tagimgalta->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','alta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$linktag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		}
		
	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Cmp::Config::cgiabmusuariosweb . "?action=listado");}
	else
		{$linktag->setproperty('href', $Cmp::Config::cgiabmusuariosweb . "?action=view&id_usuario_prov=" . $object->getProperty('id_usuario_prov'));}
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','ver');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	if ($tipo eq "GRANDE")
		{			
			if ($object->getProperty('id_usuario_prov'))
				{
					my $linktag = Std::HTMLObject->new();
					$linktag->setproperty('tipo', 'link');
					$linktag->setproperty('name', 'linkeditar');
					$linktag->setproperty('href', $Cmp::Config::cgiabmusuariosweb . "?action=edit&id_usuario_prov=" . $object->getProperty('id_usuario_prov'));
					$linktag->setproperty('content',$tagimgedit->gethtml());
					my $atributos=undef;
					$linktag->setproperty('atributos',$atributos);

					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','editar');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$linktag->gethtml());
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$txt_botonera.=$tag->gethtml();
				}
			else
				{
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','editar');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$tagimgeditinhab->gethtml());
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$txt_botonera.=$tag->gethtml();
				}			
	}
		
	# Armo celda de Eliminación
	if ($object->getProperty('id_usuario_prov'))
		{	
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkdelete');
			$linktag->setproperty('href', "javascript:elimina('eliminar Usuario','" . $Cmp::Config::cgiabmusuariosweb . "?action=delete&id_usuario_prov=" . $object->getProperty('id_usuario_prov') . "');");
			$linktag->setproperty('content',$tagimgdelete->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','delete');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$linktag->gethtml());
			
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		}
	else
		{
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','delete');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$tagimgdeleteinhab->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		}			
				
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub descartar {
	my $object = shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Descarto usuario: ' . $object->getProperty('id_usuario_prov') . ' ....');

	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();
	$client->addHeader('X-ISA-API-KEY', encode_base64($Cmp::Config::API_KEY)); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($Cmp::Config::HOST_WS);

	### LLAMO AL WEBSERVICE DE ACTUALIZACION DE ESTADO DE usuario
	$client->POST('/isa_api/CambioEstadoComprobante', 'id_usuario_prov=' . $object->getProperty('id_usuario_prov') . '&cod_estado=DE', $headers);

	my $response = &from_json($client->responseContent());
	
	if ($response->{'estado'} eq "error")
	{
		$object->setProperty( 'error_message', $response->{'msg'} );
		return 0;
	}

	#print "<hr>Cambio el estado!!! ";
	#print "---> Respuesta Completa: ";
	#print Dumper($response);			
	
	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						UPDATE cmp_usuarios_prov
							SET cod_estado	= 'DE' 
							WHERE id_usuario_prov 	= " . $object->getProperty('id_usuario_prov') . "
					";

	my $query = Std::Query->new( $object->{'CONEXION'} );
	$query->ejecuta($txtconsulta);	
	
	return 1;
}

sub borraImpuesto {
	my $object = shift;
	my $linea_aux = shift;
	
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Borro linea de impuesto usuario: ' . $object->getProperty('id_usuario_prov') . ' linea: ' . $linea_aux . ' ....');

	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						DELETE FROM cmp_imp_Usuarios_Web
							WHERE id_usuario_prov 	= " . $object->getProperty('id_usuario_prov') . "
							  AND linea = " . $linea_aux . "
					";

	my $query = Std::Query->new( $object->{'CONEXION'} );
	$query->ejecuta($txtconsulta);	
	
	return 1;
}

sub setenproceso {
	my $object = shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Seteo en proceso usuario: ' . $object->getProperty('id_usuario_prov') . ' ....');

	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();
	$client->addHeader('X-ISA-API-KEY', encode_base64($Cmp::Config::API_KEY)); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($Cmp::Config::HOST_WS);

	### LLAMO AL WEBSERVICE DE ACTUALIZACION DE ESTADO DE usuario
	$client->POST('/isa_api/CambioEstadoComprobante', 'id_usuario_prov=' . $object->getProperty('id_usuario_prov') . '&cod_estado=PR', $headers);

	my $response = &from_json($client->responseContent());
	
	if ($response->{'estado'} eq "error")
	{
		$object->setProperty( 'error_message', $response->{'msg'} );
		return 0;
	}

	#print "<hr>Cambio el estado!!! ";
	#print "---> Respuesta Completa: ";
	#print Dumper($response);			
	
	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						UPDATE cmp_usuarios_prov
							SET cod_estado	= 'PR' 
							WHERE id_usuario_prov 	= " . $object->getProperty('id_usuario_prov') . "
					";

	my $query = Std::Query->new( $object->{'CONEXION'} );
	$query->ejecuta($txtconsulta);	
	
	return 1;
}

sub actualizoUsuario {
	my $object = shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Agregando nuevo usuario');
	
	if (!$object->setDataEmpresaProveedor())
		{
			return 0;
		}
	
	#===========================================
	# ACTUALIZO AL USUARIO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						UPDATE cmp_usuarios_prov
							SET cod_provee 		= '" . 	$object->getProperty('cod_provee') . "',
								nombre 			= '" . 	$object->getProperty('nombre') . "',
								apellido 		= '" . 	$object->getProperty('apellido') . "',
								email_usuario 	= '" . 	$object->getProperty('email_usuario') . "',
								password 		= '" . 	$object->getProperty('password') . "',
								habilitado 		= '" . 	$object->getProperty('habilitado') . "',
								usuario_interno	= '" . 	$object->getProperty('usuario_interno') . "',
								observaciones 	= '" . 	$object->getProperty('observaciones') . "'
							WHERE id_usuario_prov = " . $object->getProperty('id_usuario_prov') . "								
						";
							
	$Std::Config::debugging_digikol->ShowOnDebug( '<br>Actualizo usuario:' . $txtconsulta);
							
	my $query = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec = $query->ejecuta($txtconsulta);
		
	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();

	$client->addHeader('X-ISA-API-KEY', $object->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($object->setWebService($object->getProperty('id_sucursal')));

	my $parametros =  'id_sucursal=' 	. $object->getProperty('id_sucursal') .
					 '&cod_provee=' 	. $object->getProperty('cod_provee') . 
					 '&razon_social=' 	. $object->getProperty('nom_provee') . 
					 '&cuit=' 			. $object->getProperty('n_cuit') . 
					 '&nombre=' 		. $object->getProperty('nombre') . 
					 '&apellido=' 		. $object->getProperty('apellido') . 
					 '&password=' 		. $object->getProperty('password') . 
					 '&email_usuario=' 	. $object->getProperty('email_usuario') . 
					 '&habilitado=' 	. $object->getProperty('habilitado') . 
					 '&usuario_interno='. $object->getProperty('usuario_interno') . 
					 '&observaciones=' 	. $object->getProperty('observaciones');
	
	
	$client->POST('/isa_api/ModificacionUsuarioProveedor', $parametros, $headers);
	
	my $response = &from_json($client->responseContent());
	
	if ($response->{'estado'} eq "error")
	{
		$object->setProperty('error_message', $response->{'msg'} );
		return 0;
	}
	
	return 1;
}


sub eliminoUsuario {
	my $object = shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Eliminando usuario');
	
	#===========================================
	# ACTUALIZO AL USUARIO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						DELETE FROM cmp_usuarios_prov
							WHERE id_usuario_prov = " . $object->getProperty('id_usuario_prov') . "								
						";
							
	$Std::Config::debugging_digikol->ShowOnDebug( '<br>Elimino usuario:' . $txtconsulta);
							
	my $query = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec = $query->ejecuta($txtconsulta);
		
	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();

	$client->addHeader('X-ISA-API-KEY', $object->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($object->setWebService($object->getProperty('id_sucursal')));

	$client->POST('/isa_api/BajaUsuarioProveedor', 'email_usuario=' . $object->getProperty('email_usuario'), $headers);

	my $response = &from_json($client->responseContent());
	
	if ($response->{'estado'} eq "error")
	{
		$object->setProperty('error_message', $response->{'msg'} );
		return 0;
	}
	
	return 1;
}

sub ingresoUsuario {
	my $object = shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Agregando nuevo usuario');
	
	if (!$object->setDataEmpresaProveedor())
		{
			return 0;
		}
	
	#===========================================
	# AGREGO AL USUARIO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						INSERT INTO cmp_usuarios_prov
							(
								id_sucursal,
								cod_provee,
								nombre,
								apellido,
								email_usuario,
								password,
								habilitado,
								usuario_interno,
								observaciones
							) VALUES (
								'" . $object->getProperty('id_sucursal') . "',
								'" . $object->getProperty('cod_provee') . "',
								'" . $object->getProperty('nombre') . "',
								'" . $object->getProperty('apellido') . "',
								'" . $object->getProperty('email_usuario') . "',
								'" . $object->getProperty('password') . "',
								'" . $object->getProperty('habilitado') . "',
								'" . $object->getProperty('usuario_interno') . "',
								'" . $object->getProperty('observaciones') . "'
							); SELECT SCOPE_IDENTITY() as id_usuario_prov;";
							
	$Std::Config::debugging_digikol->ShowOnDebug( '<br>Inserto usuario:' . $txtconsulta);

	my $query = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec = $query->queryrecord($txtconsulta);
	
	$object->setProperty('id_usuario_prov',	$query_rec->{'id_usuario_prov'});
	
	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();
	
	$client->addHeader('X-ISA-API-KEY', $object->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($object->setWebService($object->getProperty('id_sucursal')));
	
	#$client->addHeader('X-ISA-API-KEY', encode_base64($Cmp::Config::API_KEY)); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	#$client->setHost($Cmp::Config::HOST_WS);

	my $parametros =  'id_sucursal=' 	. $object->getProperty('id_sucursal') .
					 '&cod_provee=' 	. $object->getProperty('cod_provee') . 
					 '&razon_social=' 	. $object->getProperty('nom_provee') . 
					 '&cuit=' 			. $object->getProperty('n_cuit') . 
					 '&nombre=' 		. $object->getProperty('nombre') . 
					 '&apellido=' 		. $object->getProperty('apellido') . 
					 '&password=' 		. $object->getProperty('password') . 
					 '&email_usuario=' 	. $object->getProperty('email_usuario') . 
					 '&habilitado=' 	. $object->getProperty('habilitado') . 
					 '&usuario_interno='. $object->getProperty('usuario_interno') . 
					 '&observaciones=' 	. $object->getProperty('observaciones');
	
	
	$client->POST('/isa_api/AltaUsuarioProveedor', $parametros, $headers);

	my $response = &from_json($client->responseContent());
	
	if ($response->{'estado'} eq "error")
	{
		my $txtconsulta  = "
							DELETE FROM cmp_usuarios_prov
								WHERE id_usuario_prov = " . $object->getProperty('id_usuario_prov') . "								
							";
								
		$Std::Config::debugging_digikol->ShowOnDebug( '<br>Elimino usuario:' . $txtconsulta);
								
		my $query = Std::Query->new( $object->{'CONEXION'} );
		my $query_rec = $query->ejecuta($txtconsulta);
			
		$object->setProperty('error_message', $response->{'msg'} );
		return 0;
	}
	
	return 1;
}

sub setApiKey {
	my $object = shift;
	my $id_sucursal = shift;

	my $retorno = $Cmp::Config::API_KEY;
		
	if ($id_sucursal eq $Cmp::Config::ID_SUCURSAL_NAVIJET){
		$retorno = $Cmp::Config::API_KEY_NAVIJET;
	}elsif ($id_sucursal eq $Cmp::Config::ID_SUCURSAL_CRUISING){
		$retorno = $Cmp::Config::API_KEY_CRUISING;
	}
	
	return encode_base64($retorno);
}

sub setWebService {
	my $object = shift;
	my $id_sucursal = shift;

	my $retorno = $Cmp::Config::HOST_WS;
	if ($id_sucursal == $Cmp::Config::ID_SUCURSAL_NAVIJET){
		$retorno = $Cmp::Config::HOST_WS_NAVIJET;
	}elsif ($id_sucursal eq $Cmp::Config::ID_SUCURSAL_CRUISING){
		$retorno = $Cmp::Config::HOST_WS_CRUISING;
	}
	
	return $retorno;
}

sub setDataEmpresaProveedor {
	my $object = shift;
	my $errores="";
	
	#==== Empresa
	my $query = Std::Query->new($object->{'CONEXION'});
	
	my $queryst="
					SELECT empresa_nombre, empresa_base, dir_docum 
						FROM " . $Cmp::Config::tablaempresas  . "  e 
						WHERE id_sucursal = " . $object->getProperty('id_sucursal') . " 
				";

	$Std::Config::debugging_digikol->ShowOnDebug( '<br>Traigo Sucursal:' . $queryst);

	my $query_rec = $query->queryrecord($queryst);
	if (!$query_rec->{'empresa_base'})
	{
		$object->setProperty('error_message', 'La sucursal no existe o no tiene base asociada' );
		return 0;
	}
	
	my $query_rec = $query->queryrecord($queryst);
	
	$object->setProperty('empresa_nombre' 	,	$query_rec->{'empresa_nombre'});
	$object->setProperty('empresa_base' 	,	$query_rec->{'empresa_base'});
	$object->setProperty('dir_docum' 		,	$query_rec->{'dir_docum'});
	$object->setProperty('tabla_proveedores',	$query_rec->{'empresa_base'} . ".dbo.CPA01 as proveedores");
	
	#==== Proveedor
	my $query      = Std::Query->new($object->{'CONEXION'});			
	my $queryst="
					SELECT COD_PROVEE, NOM_PROVEE, N_CUIT
						FROM " . $object->getProperty('tabla_proveedores') . "  
						WHERE cod_provee = '" . $object->getProperty('cod_provee') . "'
				";

	$Std::Config::debugging_digikol->ShowOnDebug( '<br>Traigo Proveedor:' . $queryst);
	
	my $query_rec = $query->queryrecord($queryst);
	
	if (!$query_rec->{'COD_PROVEE'}	)
	{
		$object->setProperty('error_message', 'El proveedor (' . $object->getProperty('cod_provee') . ') no existe.' );
		return 0;
	}
		
	$object->setProperty('nom_provee',	$query_rec->{'NOM_PROVEE'});
	$object->setProperty('n_cuit',	$query_rec->{'N_CUIT'});
	
	return 1;
}

1;
